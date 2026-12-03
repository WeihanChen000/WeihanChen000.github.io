# Returning to RecSys · DSC6026

研究对象是 2015–2025 年 ACM RecSys 主会研究论文的作者合作网络。项目追踪新作者何时再次发表，也考察哪些论文把此前分开的合作群体连在一起。

**队友从这里开始 → [项目交接说明](HANDOFF.md)**

[英文报告 PDF](Final_Report.pdf) · [中文图文解读](REPORT.md) · [英文可编辑稿](Final_Report.md) · [完整项目 ZIP](DSC6026_RecSys_Study.zip)

## Reproduce the project

Use Python 3.12. From this folder, run `python run_all.py`. In a fresh environment, first install the listed dependencies with `python -m pip install -r requirements.txt`. The analysis and report build then run offline from the bundled data. On the original machine the runner also recognises the bundled PDF runtime. No GPU is required.

## Files to inspect

| Question | Files |
|---|---|
| Which publications and bylines are included? | data/2015_2023.json, data/2024_2025.json, data/identities.json and results/paper_index.csv |
| How were the four snapshots modelled? | results/network_before_2020.graphml through network_before_2023.graphml. Open in Gephi or NetworkX. Nodes have author labels, component and Louvain community IDs. Edge weights count shared papers |
| How were the important nodes identified? | results/centrality_top10.csv gives rankings. results/centrality_cases_2023.csv gives the leaders' paper keys, degree, weighted degree and the sizes of the connected pieces after removing each leader separately. |
| Which research appears in the largest component? | results/community_papers_2023.csv lists its pre-2023 papers. The composition column gives community ID and number of byline authors. A strict majority determines the paper assignment. |
| Who returned, with which partners? | results/cohorts.csv and results/partner_audit.csv. Each retained paper key resolves at https://dblp.org/rec/ followed by the key |
| How sensitive are the conclusions? | results/standardisation_cells.csv, leave_one_cohort_out.csv, leave_one_team_out.csv, identity_scenarios.csv, review.json and summary.json, all in results/ |
| When do people come back, with whom and for how long? | return_paths.py produces first_returns.csv, return_timing.csv, return_window_intervals.csv, return_ties.csv, tie_retention.csv and within_author_ties.csv in results/. |
| Can structure forecast new pairs? | forecast_links.py produces link_scores.csv, link_opportunities.csv, new_historical_pairs.csv and link_paper_influence.csv. Each test uses all previously unconnected pairs of known authors. |
| How much structure follows from team sizes and productivity alone? | structure_controls.py produces byline_null_runs.csv (132 draws plus three observed graphs) and partition_stability.csv (90 Louvain partitions summarised against the full-count reference). |
| Which papers joined earlier components? | trace_mergers.py writes component_growth.csv, component_origins.csv and component_paper_deletions.csv. Every omission is evaluated individually against the corresponding year-end graph. |
| Can titles predict first links across components? | title_forecast.py writes title_forecast_scores.csv, title_placebos.csv (234 profile permutations) and cross_component_ranks.csv (all 112 hits, their tie-aware ranks, paper keys and shared terms). |
| Which authors hold teams together, and when do other paths appear? | broker_followup.py runs 4,222 individual deletions; results/broker_deletions.csv gives the author-level results and broker_followup.csv gives the four snapshot totals. broker_paper_omissions.csv tests follow-up papers individually for each maximum-loss author. Figure 11 in the results directory plots the two follow-up horizons. |
| Where do the reports come from? | figures.py renders ten figures. run_all.py embeds the figures used by the Chinese HTML. render_pdf.py builds the English PDF from Final_Report.md. |
| Can earlier outcomes train a better ranking? | learned_forecast.py fits two expanding-window logistic models. learned_training_pairs.csv records positive and sampled negative pairs by year, learned_link_coefficients.csv gives standardised weights, and learned_link_scores.csv reports all-pair and cross-component results. verify_results.py independently checks training labels, year boundaries, tie-aware scores and the largest network omissions. |

## Data and interpretation

The frozen input contains 720 eligible papers from 2015–2025. The collection and filtering rules, cohort windows, sources and limitations are in the report. The runner rebuilds results from this snapshot; it does not re-download or update the proceedings. Written interpretation is keyed to this fixed snapshot. All three explicitly flagged Hao Yang bylines were matched to DBLP profile 54/4089-7. The 64 alternative mappings are a stress test of the identity decision.
