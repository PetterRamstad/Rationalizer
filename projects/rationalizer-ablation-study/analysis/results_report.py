from __future__ import annotations

"""Results report in demo (synthetic) or real-data mode.

Run from project folder:
  python -m analysis.results_report --mode demo
  python -m analysis.results_report --mode real --input study_events.csv
Demo results are fabricated and must never be reported as empirical findings.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import friedmanchisquare, wilcoxon
from statsmodels.stats.multitest import multipletests
from analysis.analysis_template import (CONDITIONS, RATING_MEASURES, condition_descriptives,
    derive_participation, detect_prompt_versions, fit_firth_logistic, fit_primary_gee, gee_is_usable, load_events, paired_mcnemar_comparisons, response_table, validate_sessions)

SEED = 20261020
N_DEMO = 40
PARTICIPATION = {'A0': .82, 'A1': .70, 'A2': .68, 'A3': .62, 'A4': .72}
RATING_MEANS = {
 'agency': [5.6,5.2,4.8,5.0,5.3], 'authenticity': [5.5,5.1,4.7,4.9,5.2],
 'helpfulness': [5.7,5.2,5.1,4.8,5.3], 'influence': [3.0,3.2,4.0,3.5,3.3],
 'effort': [3.4,3.8,3.9,4.1,3.7]}
LABELS = {'agency':'Agency','authenticity':'Authenticity','helpfulness':'Helpfulness','influence':'Perceived influence','effort':'Mental effort'}

def simulate_demo(n=N_DEMO, seed=SEED):
    """Create deterministic, entirely fictional data to test report formatting."""
    rng=np.random.default_rng(seed); rows=[]
    for person in range(n):
        code=f'DEMO-SYNTH-{person+1:03d}'; person_effect=rng.normal(0,.7)
        order=list(rng.permutation(CONDITIONS))
        for position,condition in enumerate(order):
            p=np.clip(PARTICIPATION[condition]+person_effect*.045,.05,.98)
            participates=rng.random()<p
            pattern=rng.choice(['self_text_only','suggestions_only','both','neither'],p=[.32,.18,.32,.18] if participates else [0,0,0,1])
            final_text='' if pattern in ('suggestions_only','neither') else 'Synthetic fictional explanation.'
            selected=['Synthetic candidate'] if pattern in ('suggestions_only','both') else []
            pre='Initial fictional text.' if rng.random() < {'A0':.57,'A1':.51,'A2':.43,'A3':.46,'A4':.52}[condition] else ''
            ratings={k:int(np.clip(np.rint(rng.normal(means[CONDITIONS.index(condition)]+person_effect*.15,1)),1,7)) for k,means in RATING_MEANS.items()}
            rows.append({'participant_code':code,'condition_code':condition,'item_id':f'DEMO-Q{(position+person)%5+1}',
                'trial_position':position,'rating':int(rng.integers(1,8)),'pre_display_text':pre,'final_text':final_text,
                'selected_rationales':selected,'not_selected_rationales':['Synthetic alternative'],
                'rationale_participation':bool(final_text.strip() or selected),'outcome_ratings':ratings,
                **{f'outcome_ratings.{k}':v for k,v in ratings.items()},'generation_ms':int(rng.normal(1300,220)),
                'elapsed_ms':int(rng.normal(38000,5000)),'task_duration_ms':int(rng.normal(12000,2500)),'reflection_wait_ms':15000})
    return pd.DataFrame(rows)

def md_table(df):
    if df.empty: return '_No estimable results._'
    d=df.copy()
    for c in d.columns:
        if pd.api.types.is_float_dtype(d[c]): d[c]=d[c].map(lambda x:'NA' if pd.isna(x) else f'{x:.3f}')
    headers = [str(c) for c in d.columns]
    values = [[str(value) for value in row] for row in d.astype(str).itertuples(index=False, name=None)]
    widths = [max(len(headers[i]), *(len(row[i]) for row in values)) for i in range(len(headers))]
    header = "| " + " | ".join(headers[i].ljust(widths[i]) for i in range(len(headers))) + " |"
    rule = "| " + " | ".join("-" * widths[i] for i in range(len(headers))) + " |"
    body = ["| " + " | ".join(row[i].ljust(widths[i]) for i in range(len(headers))) + " |" for row in values]
    return "\n".join([header, rule, *body])

TASK_LABELS = {'Q1':'Q1 booking','Q2':'Q2 library','Q3':'Q3 registration','Q4':'Q4 basket','Q5':'Q5 form'}

def design_balance(responses):
    """Condition-by-task and condition-by-position counts, plus participation per cell.

    Counterbalancing does not make tasks equivalent, so these tables let readers
    judge how much condition effects could be confounded with task or order.
    """
    d=responses.copy()
    d['task']=d['item_id'].map(lambda x: TASK_LABELS.get(x,x))
    d['position']=pd.to_numeric(d['trial_position'],errors='coerce').astype('Int64')+1
    d['participated']=d['rationale_participation'].astype(float)
    out={}
    for key,col in (('task','task'),('position','position')):
        counts=pd.crosstab(d['condition_code'],d[col]).reindex(CONDITIONS,fill_value=0)
        rates=d.pivot_table(index='condition_code',columns=col,values='participated',aggfunc='mean').reindex(index=CONDITIONS,columns=counts.columns)
        cells=counts.astype(str)+' ('+rates.map(lambda x:'–' if pd.isna(x) else f'{x:.2f}')+')'
        cells.columns=[f'{key} {c}' if key=='position' else str(c) for c in cells.columns]
        out[key]=cells.reset_index().rename(columns={'condition_code':'condition'})
    marg=d.groupby('task').agg(n_trials=('participated','size'),participation_rate=('participated','mean')).reset_index()
    pos=d.groupby('position').agg(n_trials=('participated','size'),participation_rate=('participated','mean')).reset_index()
    pos['position']=pos['position'].astype(str)
    return out['task'],out['position'],marg,pos

PATTERNS=('both','self_text_only','suggestions_only','neither')

def prompt_version_tables(responses, events):
    """Participant counts per detected prompt version, and descriptive outcome rates
    per condition split by version. Descriptive only: no tests."""
    versions=detect_prompt_versions(events)
    counts=versions.groupby('prompt_version').agg(n_participants=('participant_code','size'),participants=('participant_code',lambda x:', '.join(sorted(x)))).reset_index()
    d=derive_participation(responses).merge(versions[['participant_code','prompt_version']],on='participant_code',how='left')
    d['prompt_version']=d['prompt_version'].fillna('no generation events')
    d['participated']=d['rationale_participation_derived'].astype(float)
    for pat in PATTERNS: d[f'{pat}_rate']=d['participation_pattern_derived'].eq(pat).astype(float)
    rates=d.groupby(['prompt_version','condition_code']).agg(n_trials=('participated','size'),participation_rate=('participated','mean'),**{f'{p}_rate':(f'{p}_rate','mean') for p in PATTERNS}).reset_index()
    rates['condition_code']=pd.Categorical(rates['condition_code'],CONDITIONS)
    rates=rates.sort_values(['prompt_version','condition_code']).rename(columns={'condition_code':'condition'})
    rates['condition']=rates['condition'].astype(str)
    return counts,rates

def rating_results(responses):
    omnibus=[]; contrasts=[]
    for measure in RATING_MEASURES:
        col=f'outcome_ratings.{measure}'
        if col not in responses: continue
        d=responses[['participant_code','condition_code',col]].copy(); d[col]=pd.to_numeric(d[col],errors='coerce')
        wide=d.pivot_table(index='participant_code',columns='condition_code',values=col,aggfunc='last').reindex(columns=CONDITIONS).dropna()
        if len(wide)<3: continue
        stat,p=friedmanchisquare(*(wide[c].to_numpy() for c in CONDITIONS))
        omnibus.append({'measure':LABELS.get(measure,measure),'n':len(wide),'friedman_chi_square':stat,'df':4,'p_value':p,'kendalls_W':stat/(len(wide)*4),**{f'mean_{c}':wide[c].mean() for c in CONDITIONS}})
        local=[]
        for c in CONDITIONS[1:]:
            diff=wide[c]-wide['A0']
            try: pval=float(wilcoxon(diff,method='auto').pvalue)
            except ValueError: pval=1.0
            local.append({'measure':LABELS.get(measure,measure),'contrast':f'{c} vs A0','n':len(wide),'mean_A0':wide.A0.mean(),'mean_ablation':wide[c].mean(),'mean_difference':diff.mean(),'p_unadjusted':pval})
        adjusted=multipletests([x['p_unadjusted'] for x in local],method='holm')[1]
        for row,adj in zip(local,adjusted): row['p_holm_within_measure']=adj; contrasts.append(row)
    return pd.DataFrame(omnibus),pd.DataFrame(contrasts)

def make_report(responses, mode, issues, events=None):
    demo=mode=='demo'; desc=condition_descriptives(responses); ratings, rating_pairs=rating_results(responses)
    out=['# Rationalizer ablation study: results report','',
      ('> **SYNTHETIC DEMONSTRATION ONLY.** All participant rows and statistics below are fabricated for testing the reporting workflow. They are not empirical findings and must not be cited or submitted as real results.' if demo else '> **OBSERVED-DATA MODE.** Results were calculated from the supplied application export. Verify exclusions, protocol deviations, and the preregistered analysis plan before final interpretation.'),'',
      '## 1. Dataset and validation','',f'- Mode: {mode}',f'- Response rows: {len(responses)}',f"- Unique participant codes: {responses.participant_code.nunique() if 'participant_code' in responses else 0}",f'- Validation issues: {len(issues)}']
    out += [f'- {x}' for x in issues] if issues else ['- No issues flagged by structural validation.']
    out += ['', '## 2. Descriptive outcomes','', 'Primary participation is derived as non-empty final text OR at least one selected suggestion. Self-text-only does not prove unaided authorship because the final text may have been edited after suggestions appeared.','',md_table(desc),'']
    try:
        by_task,by_pos,task_marg,pos_marg=design_balance(responses)
        out += ['### 2.1 Design balance: condition by task and by position','',
          'Each cell shows the number of trials, with the participation rate in brackets. Tasks are not equivalent, and the Williams-style schedule balances order only across complete sets of sequences, so small samples can leave conditions unevenly spread over tasks and positions.','',
          '**Condition × task**','',md_table(by_task),'','**Condition × trial position** (1 = first task in the session)','',md_table(by_pos),'',
          '**Participation by task (all conditions)**','',md_table(task_marg),'','**Participation by trial position (all conditions)**','',md_table(pos_marg),'']
    except (KeyError,ValueError) as e: out += [f'Design-balance tables could not be built: {e}','']
    out += ['### 2.2 Prompt-version sensitivity','',
      'The rationale-generation prompt gained extra evidence-grounding sentences during data collection (v1 = original, v2 = evidence-grounding-v2), while the logged prompt_template_version label stayed the same. The version for each participant is detected by rebuilding every context-free generation prompt with both frozen prompt versions and matching its sha256 against the logged prompt_sha256. Only prompts without task context can be rebuilt (in practice the A1 trial), so each participant\'s label rests on one trial and assumes the version did not change within a session. The split below is descriptive only; no tests are run because the version groups are tiny and version is confounded with recruitment order.','']
    if events is None:
        out += ['Prompt-version detection was not run: no raw event export is available in this mode.','']
    else:
        try:
            counts,rates=prompt_version_tables(responses,events)
            out += ['**Participants per detected prompt version**','',md_table(counts),'',
              '**Participation and response-pattern rates by prompt version and condition**','',md_table(rates),'']
        except (KeyError,ValueError,TypeError,ImportError) as e: out += [f'Prompt-version detection could not be run: {e}','']
    out += [
      '## 3. Primary outcome: planned A0 contrasts','','### 3.1 Logistic GEE','','Participant-clustered marginal logistic GEE adjusts for condition, task item and trial position. Odds ratios above 1 indicate higher odds of participation in the ablation than A0. Holm adjustment covers the four planned contrasts.','']
    gee=None
    try:
        _,gee,n=fit_primary_gee(responses)
    except (ValueError,KeyError,ImportError,np.linalg.LinAlgError) as e: reason=f'the model raised an error ({e})'
    usable,why=gee_is_usable(gee) if gee is not None else (False,reason)
    if usable: out += [f'Complete sessions: {n}.', '',md_table(gee),'']
    else:
        out += [f'The planned GEE is not reported because it is not estimable: {why}. This happens when a condition has 0% or 100% participation.','',
          '### 3.1b Fallback: Firth-penalised logistic regression','',
          'Added after data were viewed because the planned GEE was not estimable. Same terms as the GEE (condition vs A0, task item, trial position). Firth penalisation gives finite estimates when one condition has 0% or 100% participation. Intervals are participant-level percentile bootstrap 95% CIs (2,000 resamples), which respect the repeated-measures design. p-values are penalised likelihood-ratio tests that treat trials as independent, Holm-adjusted across the four contrasts; read them together with the intervals.','']
        try:
            firth,n=fit_firth_logistic(responses,bootstrap_reps=2000,seed=SEED); out += [f'Complete sessions: {n}.','',md_table(firth),'']
        except (ValueError,KeyError,ImportError,np.linalg.LinAlgError) as e: out += [f'Firth model could not be fit: {e}','']
    out += ['### 3.2 Paired exact McNemar sensitivity analysis','','Risk difference is ablation minus A0; intervals are participant-level bootstrap 95% CIs. Exact McNemar p-values are Holm-adjusted across four contrasts.','']
    try:
        paired,n=paired_mcnemar_comparisons(responses,bootstrap_reps=4000,seed=SEED); out += [f'Complete sessions: {n}.','',md_table(paired),'']
    except (ValueError,KeyError,ImportError) as e: out += [f'Paired analysis could not be calculated: {e}','']
    out += ['## 4. Secondary 1–7 user ratings','','Friedman tests are omnibus within-participant tests across conditions. Paired Wilcoxon tests compare each ablation with A0; Holm adjustment is applied within each rating measure.','', '### 4.1 Omnibus tests and condition means','',md_table(ratings),'','### 4.2 Planned paired contrasts','',md_table(rating_pairs),'',
      '## 5. Interpretation and limitations','',
      'Report effect estimates and confidence intervals alongside p-values. A p-value is not the probability that a hypothesis is true, and a non-significant result is not proof of no effect. Do not select whichever candidate model gives the preferred result. The task bank contains different fictional tasks; counterbalancing does not make tasks equivalent. Inspect condition-by-item and condition-by-position patterns, sparse outcomes, convergence, and missingness.','',
      'The rating items are project-specific and unvalidated unless the protocol documents otherwise. Clicks and selections alone do not establish trust, influence, authorship, or rationale quality. Small pilot samples are useful for checking feasibility and pipeline behavior, not automatically for reliable effect estimation.','',
      ('**All statistics in this report are synthetic and have no evidential value.**' if demo else 'This script does not decide exclusions or replace the approved/preregistered analysis plan.'),'']
    return '\n'.join(out)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--mode',choices=['demo','real'],required=True)
    parser.add_argument('--input',type=Path,help='Application event CSV; required in real mode')
    parser.add_argument('--output',type=Path)
    parser.add_argument('--demo-n',type=int,default=N_DEMO)
    parser.add_argument('--seed',type=int,default=SEED)
    args=parser.parse_args()
    if args.mode=='real':
        if not args.input: parser.error('--input is required with --mode real')
        if not args.input.is_file(): parser.error(f'CSV not found: {args.input}')
        if args.demo_n!=N_DEMO or args.seed!=SEED: parser.error('--demo-n/--seed only apply to demo mode')
        events=load_events(args.input); responses=response_table(events)
    else:
        if args.input: parser.error('--input cannot be combined with --mode demo')
        if args.demo_n<3: parser.error('--demo-n must be at least 3')
        responses=simulate_demo(args.demo_n,args.seed); events=None
    issues=validate_sessions(responses)
    report=make_report(responses,args.mode,issues,events)
    output=args.output or Path('analysis/results_demo.md' if args.mode=='demo' else 'analysis/results_real.md')
    output.parent.mkdir(parents=True,exist_ok=True); output.write_text(report,encoding='utf-8')
    print(report); print(f'\nSaved report: {output.resolve()}')
if __name__=='__main__': main()
