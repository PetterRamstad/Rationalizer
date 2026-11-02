const $=id=>document.getElementById(id);
let participantCache=[],currentDetail=null;

function setNotice(message,kind="info"){
 const el=$("adminStatus");el.className="notice notice--"+kind+" admin-status";el.textContent=message;
}
function jsonRequest(url,options={}){
 return fetch(url,{credentials:"same-origin",...options,headers:{"Content-Type":"application/json",...(options.headers||{})}});
}
function appendText(parent,tag,text,className=""){
 const node=document.createElement(tag);node.textContent=text==null?"":String(text);
 if(className)node.className=className;
 parent.append(node);return node;
}
function fmtDate(value){
 if(!value)return "No activity recorded";
 const date=new Date(value);return Number.isNaN(date.getTime())?String(value):date.toLocaleString();
}
function fmtJson(value){
 try{return JSON.stringify(value,null,2)}catch{return String(value)}
}
function makeStat(label,value,detail=""){
 const card=document.createElement("article");card.className="admin-stat";
 appendText(card,"p",label,"admin-stat-label");appendText(card,"strong",value,"admin-stat-value");
 if(detail)appendText(card,"p",detail,"admin-stat-detail");return card;
}
async function refreshStatus(){
 try{
  const response=await fetch("/api/admin/status",{credentials:"same-origin"});
  const status=await response.json();
  if(!status.enabled){
   $("adminLoginPanel").hidden=false;$("adminDashboard").hidden=true;
   setNotice("Admin access is disabled. Configure RATIONALIZER_ADMIN_USERNAME, RATIONALIZER_ADMIN_PASSWORD, and a 32+ character RATIONALIZER_ADMIN_SESSION_SECRET, then restart the local server.","warning");
   $("adminLoginButton").disabled=true;return;
  }
  $("adminLoginButton").disabled=false;
  if(status.authenticated){
   $("adminLoginPanel").hidden=true;$("adminDashboard").hidden=false;
   setNotice("Signed in as "+status.username+". Participant answers and task events are read-only in this view.","success");
   await refreshParticipants();await refreshSummary();await refreshAudit();
  }else{
   $("adminLoginPanel").hidden=false;$("adminDashboard").hidden=true;
   setNotice("Admin access is enabled. Sign in to view participant progress.","info");
  }
 }catch(error){setNotice("Could not check admin configuration: "+String(error),"error")}
}
async function login(event){
 event.preventDefault();$("adminLoginButton").disabled=true;$("adminLoginError").textContent="";
 try{
  const response=await jsonRequest("/api/admin/login",{method:"POST",body:JSON.stringify({username:$("adminUsername").value,password:$("adminPassword").value})});
  const body=await response.json();
  if(!response.ok)throw new Error(body.detail||"Login failed.");
  $("adminPassword").value="";await refreshStatus();
 }catch(error){$("adminLoginError").className="notice notice--error transition-notice";$("adminLoginError").textContent=String(error)}
 finally{$("adminLoginButton").disabled=false}
}
async function logout(){
 await jsonRequest("/api/admin/logout",{method:"POST",body:"{}"});
 $("adminPassword").value="";$("participantDetail").hidden=true;await refreshStatus();
}
async function refreshParticipants(){
 const response=await fetch("/api/admin/participants",{credentials:"same-origin"});
 if(response.status===401){await refreshStatus();return}
 const body=await response.json();if(!response.ok)throw new Error(body.detail||"Could not load participants.");
 participantCache=body.participants||[];renderParticipants();
 const testCount=participantCache.filter(p=>p.is_test_account).length;
 const completeCount=participantCache.filter(p=>p.status==="complete").length;
 $("adminStats").replaceChildren(
  makeStat("Registered codes",participantCache.length,"Registered or previously active pseudonymous codes"),
  makeStat("Registered only",participantCache.filter(p=>p.status==="registered").length,"No participant session has started"),
  makeStat("In progress",participantCache.filter(p=>p.status==="in_progress").length,"Sessions not yet complete"),
  makeStat("Completed",completeCount,"All five assigned responses saved")
 );
}
async function registerParticipant(event){
 event.preventDefault();
 const button=$("registerParticipantButton"),status=$("registerParticipantStatus");
 const code=$("registerParticipantCode").value.trim();
 button.disabled=true;status.className="notice transition-notice";status.textContent="Registering code…";
 try{
  const response=await jsonRequest("/api/admin/participants/register",{method:"POST",body:JSON.stringify({participant_code:code})});
  const body=await response.json();if(!response.ok)throw new Error(body.detail||"Registration failed.");
  $("registerParticipantCode").value="";
  status.className="notice notice--success transition-notice";
  status.textContent="Registered "+body.participant_code+". The participant can now start their five-trial session.";
  await refreshParticipants();await refreshAudit();
 }catch(error){status.className="notice notice--error transition-notice";status.textContent=String(error)}
 finally{button.disabled=false}
}
function renderParticipationBars(rows){
 const wrap=$("participationBars");wrap.replaceChildren();
 rows.forEach(row=>{
  const line=document.createElement("div");line.className="admin-condition-bar-row";
  const label=appendText(line,"div",row.condition_code,"admin-condition-bar-label");
  const track=document.createElement("div");track.className="admin-condition-bar-track";
  const fill=document.createElement("div");fill.className="admin-condition-bar-fill";
  const rate=row.participation_rate==null?0:Math.max(0,Math.min(100,row.participation_rate*100));
  fill.style.width=rate+"%";track.append(fill);
  line.append(track);
  appendText(line,"div",row.n?row.participated+" / "+row.n+" ("+rate.toFixed(1)+"%)":"No data","admin-condition-bar-value");
  wrap.append(line);
 });
}
async function refreshSummary(){
 const response=await fetch("/api/admin/summary",{credentials:"same-origin"});
 if(response.status===401){await refreshStatus();return}
 const body=await response.json();if(!response.ok)throw new Error(body.detail||"Could not load condition summaries.");
 const rows=body.conditions||[];
 $("summaryDenominator").textContent=body.responses_used+" saved response records";
 $("summaryStatus").textContent=body.definition||"";
 renderParticipationBars(rows);
 const tbody=$("conditionSummaryRows");tbody.replaceChildren();
 const experienceValues={};
 rows.forEach(row=>{
  const tr=document.createElement("tr"),patterns=row.patterns||{},rate=row.participation_rate;
  appendText(tr,"td",row.condition_code,"admin-code");
  appendText(tr,"td",row.n);
  appendText(tr,"td",rate==null?"Not available":row.participated+" / "+row.n+" ("+(rate*100).toFixed(1)+"%)");
  appendText(tr,"td",patterns.self_text_only||0);
  appendText(tr,"td",patterns.suggestions_only||0);
  appendText(tr,"td",patterns.both||0);
  appendText(tr,"td",patterns.none||0);
  const ratings=row.ratings||{},ratingN=Object.values(ratings).reduce((a,b)=>a+b,0);
  const ratingSum=Object.entries(ratings).reduce((a,[v,n])=>a+Number(v)*n,0);
  const distribution=Array.from({length:7},(_,i)=>(i+1)+":"+(ratings[String(i+1)]||0)).join(" · ");
  appendText(tr,"td",ratingN?(ratingSum/ratingN).toFixed(2)+" (n="+ratingN+") · "+distribution:"Not available");
  tbody.append(tr);
  Object.entries(row.experience||{}).forEach(([key,value])=>{
   const acc=experienceValues[key]||(experienceValues[key]={sum:0,n:0});
   acc.sum+=value.mean*value.n;acc.n+=value.n;
  });
 });
 const taskBody=$("taskRatingSummaryRows");taskBody.replaceChildren();
 (body.tasks||[]).forEach(task=>{
  const tr=document.createElement("tr"),ratings=task.ratings||{};
  appendText(tr,"td",task.item_id,"admin-code");
  appendText(tr,"td",task.n);
  appendText(tr,"td",task.mean_rating==null?"Not available":task.mean_rating.toFixed(2));
  appendText(tr,"td",Array.from({length:7},(_,i)=>(i+1)+":"+(ratings[String(i+1)]||0)).join(" · "));
  taskBody.append(tr);
 });
 const exp=$("experienceSummary");exp.replaceChildren();
 const entries=Object.entries(experienceValues);
 if(!entries.length)appendText(exp,"p","Experience ratings will appear after the first saved trial.","muted");
 if(entries.length){
  appendText(exp,"h4","Overall descriptive means");
  entries.forEach(([key,value])=>exp.append(makeStat(key.charAt(0).toUpperCase()+key.slice(1), (value.sum/value.n).toFixed(2), "Across "+value.n+" valid ratings.")));
  appendText(exp,"h4","Experience ratings by condition");
  const wrap=document.createElement("div");wrap.className="admin-table-wrap";
  const table=document.createElement("table");table.className="admin-table";
  const head=document.createElement("thead"),headRow=document.createElement("tr");
  ["Condition","Agency","Authenticity","Helpfulness","Influence","Effort"].forEach(label=>appendText(headRow,"th",label));
  head.append(headRow);table.append(head);
  const expBody=document.createElement("tbody");
  rows.forEach(row=>{
   const tr=document.createElement("tr");appendText(tr,"td",row.condition_code,"admin-code");
   ["agency","authenticity","helpfulness","influence","effort"].forEach(key=>{
    const value=(row.experience||{})[key];
    appendText(tr,"td",value?value.mean.toFixed(2)+" (n="+value.n+")":"Not available");
   });
   expBody.append(tr);
  });
  table.append(expBody);wrap.append(table);exp.append(wrap);
 }
}
async function recordTechnicalIssue(event){
 event.preventDefault();
 if(!currentDetail||!currentDetail.session)return;
 const button=$("recordTechnicalIssue"),status=$("technicalIssueStatus");
 button.disabled=true;status.className="notice transition-notice";status.textContent="Recording issue…";
 try{
  const category=$("technicalIssueCategory").value;
  const response=await jsonRequest("/api/admin/participants/"+encodeURIComponent(currentDetail.participant_code)+"/issues",{method:"POST",body:JSON.stringify({category})});
  const body=await response.json();if(!response.ok)throw new Error(body.detail||"Could not record issue.");
  status.className="notice notice--success transition-notice";status.textContent="Recorded "+body.category.replaceAll("_"," ")+".";
  await openParticipant(currentDetail.participant_code);await refreshParticipants();await refreshAudit();
 }catch(error){status.className="notice notice--error transition-notice";status.textContent=String(error)}
 finally{button.disabled=false}
}
async function prepareParticipant(code,button){
 button.disabled=true;
 try{
  const response=await jsonRequest("/api/admin/participants/"+encodeURIComponent(code)+"/prepare",{method:"POST",body:"{}"});
  const body=await response.json();if(!response.ok)throw new Error(body.detail||"Could not prepare participant schedule.");
  setNotice(body.new_schedule_allocated?"Five-trial schedule prepared and locked for "+code+".":"An existing schedule is already assigned to "+code+".","success");
  await refreshParticipants();await refreshAudit();await openParticipant(code);
 }catch(error){setNotice(String(error),"error")}
 finally{button.disabled=false}
}
function renderParticipants(){
 const query=$("participantSearch").value.trim().toLowerCase();
 const rows=participantCache.filter(p=>p.participant_code.toLowerCase().includes(query));
 const body=$("participantRows");body.replaceChildren();
 for(const p of rows){
  const tr=document.createElement("tr");
  appendText(tr,"td",p.participant_code,"admin-code");
  const status=appendText(tr,"td",p.status.replaceAll("_"," "),"admin-pill admin-pill--"+p.status);
  appendText(tr,"td",p.responses_saved+" / 5");
  appendText(tr,"td",p.task_completions+" / 5");
  appendText(tr,"td",p.event_count);
  appendText(tr,"td",fmtDate(p.last_activity));
  const td=document.createElement("td");
  const inspect=document.createElement("button");inspect.type="button";inspect.className="admin-small-button";inspect.textContent="Inspect";inspect.addEventListener("click",()=>openParticipant(p.participant_code));td.append(inspect);
  if(p.status==="registered"){
   const prepare=document.createElement("button");prepare.type="button";prepare.className="admin-small-button";prepare.textContent="Prepare schedule";prepare.addEventListener("click",()=>prepareParticipant(p.participant_code,prepare));td.append(prepare);
  }
  tr.append(td);
  body.append(tr);
 }
 $("participantEmpty").hidden=rows.length>0;
}
async function openParticipant(code){
 try{
  const response=await fetch("/api/admin/participants/"+encodeURIComponent(code),{credentials:"same-origin"});
  const body=await response.json();if(!response.ok)throw new Error(body.detail||"Could not load participant detail.");
  currentDetail=body;renderDetail(body);$("participantDetail").hidden=false;
  $("participantDetail").scrollIntoView({behavior:"smooth",block:"start"});
 }catch(error){setNotice(String(error),"error")}
}
function renderDetail(d){
 const session=d.session, saved=d.responses||[], events=d.events||[];
 $("detailTitle").textContent=d.participant_code;
 $("detailSubtitle").textContent=d.is_test_account?"Synthetic/test account · reset eligible":(d.registration&&!d.session?"Registered only · schedule not yet prepared":"Non-test account · reset disabled");
 const next=session?session.next_index:0,total=session?session.schedule.length:5;
 $("detailSummary").replaceChildren(
  makeStat("Status",session?(session.complete?"Complete":"In progress"):"No session",session?fmtDate(session.updated_utc):"No session record"),
  makeStat("Responses",saved.length+" / "+total,"Latest saved response per assigned task"),
  makeStat("Task completions",new Set(events.filter(e=>e.event_type==="task_completed").map(e=>e.condition_code+"|"+e.item_id)).size,"Unique completed task assignments; task records are read-only"),
  makeStat("Recorded events",events.length,"Including generation, task and response events")
 );
 const responseMap=new Map(saved.map(r=>[r.condition_code+"|"+r.item_id,r]));
 const taskDone=new Set(events.filter(e=>e.event_type==="task_completed").map(e=>e.condition_code+"|"+e.item_id));
 const scheduleBody=$("scheduleRows");scheduleBody.replaceChildren();
 (session?.schedule||[]).forEach(t=>{
  const key=t.condition_code+"|"+t.item_id,resp=responseMap.get(key),tr=document.createElement("tr");
  appendText(tr,"td",Number(t.position)+1);appendText(tr,"td",t.condition_code);appendText(tr,"td",t.item_id);
  appendText(tr,"td",resp?"Saved":"Not saved",resp?"admin-pill admin-pill--complete":"admin-pill admin-pill--in_progress");
  appendText(tr,"td",taskDone.has(key)?"Completed":"No completion event");
  scheduleBody.append(tr);
 });
 const cards=$("responseCards");cards.replaceChildren();
 if(!saved.length)appendText(cards,"p","No saved response records for this participant.","muted");
 for(const row of saved){
  const p=row.payload||{},card=document.createElement("article");card.className="admin-response-card";
  const head=document.createElement("div");head.className="admin-response-head";
  appendText(head,"h4",row.condition_code+" · "+row.item_id);
  appendText(head,"span","Revision event #"+row.event_id,"admin-event-meta");card.append(head);
  appendText(card,"p","Initial rating: "+p.rating,"admin-answer-value");
  appendText(card,"p","Final explanation: "+(p.final_text||"(blank)"),"admin-answer");
  appendText(card,"p","Text before suggestions: "+(p.pre_display_text||"(blank)"),"admin-answer");
  appendText(card,"p","Selected suggestions ("+(p.selected_rationales||[]).length+")","admin-answer-label");
  const chosen=p.selected_rationales||[];
  if(chosen.length){const ul=document.createElement("ul");chosen.forEach(x=>appendText(ul,"li",x));card.append(ul)}else appendText(card,"p","No suggestions selected.","muted");
  appendText(card,"p","Experience ratings","admin-answer-label");
  appendText(card,"pre",fmtJson(p.outcome_ratings||{}),"admin-json");
  const rationale=row.candidate_rationales||[];
  if(rationale.length){appendText(card,"p","All generated suggestions","admin-answer-label");const ul=document.createElement("ul");rationale.forEach(x=>appendText(ul,"li",x));card.append(ul)}
  cards.append(card);
 }
 const timeline=$("eventHistory");timeline.replaceChildren();
 [...events].reverse().forEach(e=>{
  const details=document.createElement("details");details.className="admin-event";
  const summary=document.createElement("summary");
  appendText(summary,"span",e.event_type,"admin-event-type");
  appendText(summary,"span",e.condition_code+" / "+e.item_id,"admin-event-meta");
  appendText(summary,"time",fmtDate(e.timestamp_utc),"admin-event-time");details.append(summary);
  const payload=appendText(details,"pre",fmtJson(e.payload),"admin-json");timeline.append(details);
 });
 $("technicalIssuePanel").hidden=!d.session;
 $("technicalIssueStatus").textContent="";
 $("technicalIssueStatus").className="notice transition-notice";
 $("resetTestPanel").hidden=!d.is_test_account;
 $("resetPhrase").textContent="RESET "+d.participant_code;
 $("resetConfirmation").value="";$("resetStatus").textContent="";$("resetStatus").className="notice transition-notice";
 $("resetTestAccount").disabled=!d.is_test_account;
}
async function resetTestAccount(){
 if(!currentDetail||!currentDetail.is_test_account)return;
 const code=currentDetail.participant_code;
 const confirmation=$("resetConfirmation").value;
 if(confirmation!=="RESET "+code){$("resetStatus").className="notice notice--error transition-notice";$("resetStatus").textContent="The confirmation text does not match.";return}
 if(!window.confirm("Permanently delete all events and the session for "+code+"? The separate admin audit record will remain."))return;
 $("resetTestAccount").disabled=true;
 try{
  const response=await jsonRequest("/api/admin/participants/"+encodeURIComponent(code)+"/reset",{method:"POST",body:JSON.stringify({confirmation})});
  const body=await response.json();if(!response.ok)throw new Error(body.detail||"Reset failed.");
  $("resetStatus").className="notice notice--success transition-notice";
  $("resetStatus").textContent="Reset complete. Deleted "+body.events_deleted+" events and "+(body.session_deleted?"the session":"no session")+". Audit record retained.";
  $("participantDetail").hidden=true;currentDetail=null;await refreshParticipants();await refreshAudit();
 }catch(error){$("resetStatus").className="notice notice--error transition-notice";$("resetStatus").textContent=String(error)}
 finally{$("resetTestAccount").disabled=false}
}
async function refreshAudit(){
 const response=await fetch("/api/admin/audit",{credentials:"same-origin"});
 if(!response.ok)return;
 const body=await response.json(),wrap=$("auditRows");wrap.replaceChildren();
 if(!(body.entries||[]).length){appendText(wrap,"p","No admin actions have been recorded.","muted");return}
 body.entries.forEach(e=>{
  const details=document.createElement("details");details.className="admin-event";
  const summary=document.createElement("summary");
  appendText(summary,"span",e.action,"admin-event-type");
  appendText(summary,"span",e.target_participant_code,"admin-event-meta");
  appendText(summary,"time",fmtDate(e.timestamp_utc),"admin-event-time");details.append(summary);
  appendText(details,"p","Admin: "+e.admin_username);
  appendText(details,"pre",fmtJson(e.payload),"admin-json");wrap.append(details);
 });
}
$("adminLoginForm").addEventListener("submit",login);
$("registerParticipantForm").addEventListener("submit",registerParticipant);
$("technicalIssueForm").addEventListener("submit",recordTechnicalIssue);
$("logoutAdmin").addEventListener("click",logout);
$("refreshAdmin").addEventListener("click",async()=>{try{await refreshParticipants();await refreshSummary();await refreshAudit();setNotice("Overview refreshed.","success")}catch(e){setNotice(String(e),"error")}});
$("refreshAudit").addEventListener("click",refreshAudit);
$("participantSearch").addEventListener("input",renderParticipants);
$("closeDetail").addEventListener("click",()=>{$("participantDetail").hidden=true;currentDetail=null});
$("resetTestAccount").addEventListener("click",resetTestAccount);
refreshStatus();
window.setInterval(()=>{if(!$('adminDashboard').hidden){refreshParticipants().catch(e=>setNotice(String(e),'error'));refreshSummary().catch(e=>setNotice(String(e),'error'));}},15000);
