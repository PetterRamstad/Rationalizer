# Reference check (APA 7)

Checked against Crossref records (api.crossref.org, the DOI registration agency metadata for each DOI), arXiv, GitHub and Sikt search results. Method: one Crossref lookup per DOI (authors in order, year, title, venue, volume/issue, pages, publisher), plus arXiv for the preprint. Sources: `REFERENCES.md`, `study/literature_evidence_matrix.csv`, and the two added statistics references (Firth 1993; Heinze & Schemper 2002). No existing file was edited.

Caveat on article numbers: dl.acm.org returned HTTP 403 and dblp was not reachable, so CHI/TOCHI article numbers (e.g. "Article 111") could not be confirmed. Crossref gives page ranges for these papers and no article number. The corrected list therefore uses the Crossref-confirmed page ranges. APA 7 accepts a page range for conference papers.

## Verification table

| Reference (short) | Status | What was wrong / notes | Source used |
|---|---|---|---|
| Agarwal et al. (2025) CHI | corrected | Authors, year, title, DOI correct. Missing publisher (ACM) and page range (1-21). Proceedings title should be italic. | https://api.crossref.org/works/10.1145/3706598.3713564 |
| Amershi et al. (2019) CHI | corrected | "Bennett, P." should be "Bennett, P. N." (Paul N. Bennett). Missing pages (1-13) and publisher. | https://api.crossref.org/works/10.1145/3290605.3300233 |
| Buçinca, Lin et al. (2020) IUI | corrected | Pages 454-464 and DOI correct. Missing publisher (ACM); proceedings title should be italic. | https://api.crossref.org/works/10.1145/3377325.3377498 |
| Buçinca, Malaya, & Gajos (2021) | corrected | Cited as an arXiv preprint (arXiv:2102.09692). A peer-reviewed version exists: Proceedings of the ACM on Human-Computer Interaction, 5(CSCW1), 1-21, DOI 10.1145/3449287 (Crossref). The arXiv abstract page lists that DOI as a related DOI but does not say what it refers to. The published-version identification rests on Crossref's record of that DOI (title "To Trust or to Think", same three authors, 2021-04-13). Crossref's title is truncated, so the full title comes from arXiv. The matrix note "citing preprint record pending metadata verification" can be resolved by citing the published version. Authors/order and year confirmed. | https://api.crossref.org/works/10.1145/3449287 ; https://arxiv.org/abs/2102.09692 |
| Draxler et al. (2024) TOCHI | corrected | Authors, title, 31(2), DOI correct. Crossref gives pages 1-40 and no article number; "Article 25" in `REFERENCES.md` could not be confirmed. Corrected list uses 1-40. | https://api.crossref.org/works/10.1145/3637875 |
| Firth (1993) Biometrika | verified | Entry as supplied is correct: Biometrika, 80(1), 27-38, DOI 10.1093/biomet/80.1.27. | https://api.crossref.org/works/10.1093/biomet/80.1.27 |
| Heinze & Schemper (2002) Stat. Med. | verified | Entry as supplied is correct: Statistics in Medicine, 21(16), 2409-2419, DOI 10.1002/sim.1047. | https://api.crossref.org/works/10.1002/sim.1047 |
| Jakesch et al. (2023) CHI | corrected | Authors, year, title, DOI correct. Missing publisher and pages (1-15); "Article 111" unconfirmed. | https://api.crossref.org/works/10.1145/3544548.3581196 (pages 1-15 also stated in a web search result) |
| Kadoma et al. (2024) CHI | corrected | Authors (Kowe Kadoma, Marianne Aubin Le Quere, Xiyu Jenny Fu, Christin Munsch, Danaë Metaxa, Mor Naaman), year, title, DOI correct. Missing publisher and pages (1-10); "Article 1016" unconfirmed. | https://api.crossref.org/works/10.1145/3613904.3642650 |
| Lee, H.-P., et al. (2025) CHI | corrected | Authors (Hao-Ping (Hank) Lee et al.), year, title, DOI correct. Missing publisher and pages (1-22); "Article 1121" unconfirmed. | https://api.crossref.org/works/10.1145/3706598.3713778 |
| Lee, M., Liang, & Yang (2022) CoAuthor | corrected | Authors, year, title, DOI correct. Missing publisher and pages (1-19); "Article 388" unconfirmed. | https://api.crossref.org/works/10.1145/3491102.3502030 |
| Liao, Gruen, & Miller (2020) CHI | corrected | Authors (Q. Vera Liao, Daniel Gruen, Sarah Miller), year, title, DOI correct. Missing publisher and pages (1-15); "Article 88" unconfirmed. | https://api.crossref.org/works/10.1145/3313831.3376590 |
| Noy & Zhang (2023) Science | verified | Authors, year, title, 381(6654), 187-192, DOI all match. | https://api.crossref.org/works/10.1126/science.adh2586 |
| Parasuraman & Riley (1997) Human Factors | verified | Authors, year, title, 39(2), 230-253, DOI all match. | https://api.crossref.org/works/10.1518/001872097778543886 |
| Shih et al. (2026) IUI | verified | Authors in order (Meng Ting Shih, Po Yen Wu, Yun Chen Chang, Grace Yu-Chun Yen, Liwei Chan), year, title, pages 85-105, publisher ACM, DOI all match. Proceedings title should be italic. | https://api.crossref.org/works/10.1145/3742413.3789171 |
| Ollama API docs (GitHub) | verified (existence) | File exists at the cited URL (`docs/api.md`, heading "API", repo ollama/ollama). No author or date is shown, so `n.d.` is right. Retrieval date can be dropped in APA 7 for a page that changes over time only if you prefer; keep it, as this page is updated continually. | https://github.com/ollama/ollama/blob/main/docs/api.md |
| Sikt, Information for participants | verified (existence/title) | Title confirmed by search result. Direct fetch returned 403, so no date or page content was checked directly. Needs suffix `n.d.-a`. | https://www.sikt.no/en/information-participants-research-projects |
| Sikt, Legal bases | could not verify URL | Page with this title exists, but at https://sikt.no/en/study-or-research/notification-form/legal-bases. The cited URL returned 403 and did not appear in search results, so it may be an old or redirecting path. Needs suffix `n.d.-b`. | https://sikt.no/en/study-or-research/notification-form/legal-bases (via search) |
| Sikt, Notification form | corrected (URL) | The cited URL (`/en/node/112`) returned 403 and could not be checked. The page titled "Notification Form for personal data" is at https://www.sikt.no/en/notification-form-personal-data. Replace the URL. Needs suffix `n.d.-c`. | https://www.sikt.no/en/notification-form-personal-data (via search) |

Counts (19 table rows; Ollama and Sikt web pages included): verified unchanged 5 (Firth, Heinze & Schemper, Noy & Zhang, Parasuraman & Riley, Shih); existence-verified only 2 (Ollama, Sikt information for participants, the latter with only an `n.d.-a` suffix added); corrected 10 (Agarwal, Amershi, Buçinca 2020, Buçinca 2021, Draxler, Jakesch, Kadoma, Lee H.-P., Lee M., Liao) plus 1 URL correction (Sikt notification form) = 11; could not verify 1 (Sikt legal bases URL).

## Corrected reference list (APA 7, alphabetical)

Agarwal, D., Naaman, M., & Vashistha, A. (2025). AI suggestions homogenize writing toward Western styles and diminish cultural nuances. In *Proceedings of the 2025 CHI Conference on Human Factors in Computing Systems* (pp. 1-21). Association for Computing Machinery. https://doi.org/10.1145/3706598.3713564

Amershi, S., Weld, D., Vorvoreanu, M., Fourney, A., Nushi, B., Collisson, P., Suh, J., Iqbal, S., Bennett, P. N., Inkpen, K., Teevan, J., Kikin-Gil, R., & Horvitz, E. (2019). Guidelines for human-AI interaction. In *Proceedings of the 2019 CHI Conference on Human Factors in Computing Systems* (pp. 1-13). Association for Computing Machinery. https://doi.org/10.1145/3290605.3300233

Buçinca, Z., Lin, P., Gajos, K. Z., & Glassman, E. L. (2020). Proxy tasks and subjective measures can be misleading in evaluating explainable AI systems. In *Proceedings of the 25th International Conference on Intelligent User Interfaces* (pp. 454-464). Association for Computing Machinery. https://doi.org/10.1145/3377325.3377498

Buçinca, Z., Malaya, M. B., & Gajos, K. Z. (2021). To trust or to think: Cognitive forcing functions can reduce overreliance on AI in AI-assisted decision-making. *Proceedings of the ACM on Human-Computer Interaction, 5*(CSCW1), 1-21. https://doi.org/10.1145/3449287

Draxler, F., Werner, A., Lehmann, F., Hoppe, M., Schmidt, A., Buschek, D., & Welsch, R. (2024). The AI ghostwriter effect: When users do not perceive ownership of AI-generated text but self-declare as authors. *ACM Transactions on Computer-Human Interaction, 31*(2), 1-40. https://doi.org/10.1145/3637875

Firth, D. (1993). Bias reduction of maximum likelihood estimates. *Biometrika, 80*(1), 27-38. https://doi.org/10.1093/biomet/80.1.27

Heinze, G., & Schemper, M. (2002). A solution to the problem of separation in logistic regression. *Statistics in Medicine, 21*(16), 2409-2419. https://doi.org/10.1002/sim.1047

Jakesch, M., Bhat, A., Buschek, D., Zalmanson, L., & Naaman, M. (2023). Co-writing with opinionated language models affects users' views. In *Proceedings of the 2023 CHI Conference on Human Factors in Computing Systems* (pp. 1-15). Association for Computing Machinery. https://doi.org/10.1145/3544548.3581196

Kadoma, K., Aubin Le Quere, M., Fu, X. J., Munsch, C., Metaxa, D., & Naaman, M. (2024). The role of inclusion, control, and ownership in workplace AI-mediated communication. In *Proceedings of the 2024 CHI Conference on Human Factors in Computing Systems* (pp. 1-10). Association for Computing Machinery. https://doi.org/10.1145/3613904.3642650

Lee, H.-P., Sarkar, A., Tankelevitch, L., Drosos, I., Rintel, S., Banks, R., & Wilson, N. (2025). The impact of generative AI on critical thinking: Self-reported reductions in cognitive effort and confidence effects from a survey of knowledge workers. In *Proceedings of the 2025 CHI Conference on Human Factors in Computing Systems* (pp. 1-22). Association for Computing Machinery. https://doi.org/10.1145/3706598.3713778

Lee, M., Liang, P., & Yang, Q. (2022). CoAuthor: Designing a human-AI collaborative writing dataset for exploring language model capabilities. In *Proceedings of the 2022 CHI Conference on Human Factors in Computing Systems* (pp. 1-19). Association for Computing Machinery. https://doi.org/10.1145/3491102.3502030

Liao, Q. V., Gruen, D., & Miller, S. (2020). Questioning the AI: Informing design practices for explainable AI user experiences. In *Proceedings of the 2020 CHI Conference on Human Factors in Computing Systems* (pp. 1-15). Association for Computing Machinery. https://doi.org/10.1145/3313831.3376590

Noy, S., & Zhang, W. (2023). Experimental evidence on the productivity effects of generative artificial intelligence. *Science, 381*(6654), 187-192. https://doi.org/10.1126/science.adh2586

Ollama. (n.d.). *API documentation*. GitHub. Retrieved October 13, 2026, from https://github.com/ollama/ollama/blob/main/docs/api.md

Parasuraman, R., & Riley, V. (1997). Humans and automation: Use, misuse, disuse, abuse. *Human Factors, 39*(2), 230-253. https://doi.org/10.1518/001872097778543886

Shih, M. T., Wu, P. Y., Chang, Y. C., Yen, G. Y.-C., & Chan, L. (2026). Rationalizer: Leveraging LLM to support user providing the rationales behind the rating of Likert scale questionnaires. In *Proceedings of the 31st International Conference on Intelligent User Interfaces* (pp. 85-105). Association for Computing Machinery. https://doi.org/10.1145/3742413.3789171

Sikt. (n.d.-a). *Information for participants in research projects*. Retrieved October 13, 2026, from https://www.sikt.no/en/information-participants-research-projects

Sikt. (n.d.-b). *Legal bases for personal data processing in research*. Retrieved October 13, 2026, from https://sikt.no/en/study-or-research/notification-form/legal-bases

Sikt. (n.d.-c). *Notification form for personal data*. Retrieved October 13, 2026, from https://www.sikt.no/en/notification-form-personal-data

(In the final document, use an en dash in page ranges: 1–21, 454–464, etc. Hyphens are used above only for plain-text safety.)

## Could not verify

- CHI/TOCHI article numbers (`REFERENCES.md` gives Article 1117, 3, 111, 1016, 1121, 388, 88 and Article 25 for Draxler). Neither Crossref nor the sources reachable here show them; dl.acm.org returned 403. If you want article numbers instead of page ranges, copy them from the ACM DL "Cite this" box.
- Sikt pages: all three direct fetches returned 403. Titles were confirmed only through search results. The cited "legal bases" and "node/112" URLs were not confirmed; the replacement URLs come from search results and were also not fetched directly. No publication or update dates were obtained, so `n.d.` is kept. Check each link in a browser before submitting.
- Ollama page: existence and title confirmed; no date or author is shown on the page.
- Buçinca et al. (2021): the full title is taken from arXiv because Crossref's title for the published version is truncated ("To Trust or to Think"). The published version's article number was not confirmed.
- Full-text claims in the evidence matrix (sample sizes, effects) were not checked; this task covered bibliographic details only.
