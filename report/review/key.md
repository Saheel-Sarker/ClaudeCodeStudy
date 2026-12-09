# Answer key for the review panel

Written by the Main Session on 2026-12-09 from results/ and references/ only, not from report.tex.
Stored unedited by the report session. Do not change it to fit the report. Main Session says none of
these numbers should change (locked analysis ran 2026-12-02; summary.md is script-generated).
Note from Main Session: 432 is all adopters collected; 430 fall in windows W1-W3 (item 4).

1. He et al. (MSR '26) studied 806 GitHub repositories with at least 10 stars that adopted Cursor between January 2024 and March 2025, and found overall: lines added +28.6%, commits +2.6% (not clear), warnings +30.3%, complexity +41.6%, duplicated lines +7.0% (not clear). Source: references/he2026_claims.md, Table 2.

2. In Cursor, the speed gain was short-lived: in month 1, commits +55.4% and lines added +281.3%; in month 2, commits +14.5% and lines added +48.4%; after that, no clear gain. Warnings and complexity stayed raised beyond the first months. Source: references/he2026_claims.md, §4.1.1–4.1.2.

3. Like the paper, this study compares each adopter with up to 3 lookalike repositories with the same main language, chosen by similar recent history (a matching score). It estimates the effect with the same method (Borusyak imputation), controlling for age, size, contributors, stars and issues. The matching score separates adopters from lookalikes less sharply than the paper's did (AUC 0.615, against 0.83–0.91 in the paper), so the groups are closer to each other. Sources: results/match_summary_final.txt; references/he2026_claims.md §3.

4. The final sample is 354 adopters and 1,032 lookalikes. Of 432 adopters collected, 430 fall in windows W1–W3; 354 were used because they, and at least one of their lookalikes, were scanned for every month. Sources: results/panel_summary.txt; results/analysis/sample_log.csv.

5. RQ1 overall effects for Claude Code, with the paper's Cursor figure in brackets:
   - lines added +138.6% (Cursor +28.6%): Claude Code clearly higher
   - commits +32.3% (Cursor +2.6%): Claude Code clearly higher
   - warnings +24.7% (Cursor +30.3%): cannot be told apart
   - complexity +52.6% (Cursor +41.6%): cannot be told apart
   - duplicated lines −1.2% (Cursor +7.0%): cannot be told apart, and not clear
   Source: results/analysis/summary.md (RQ1) and results/analysis/rq1_vs_cursor.csv.

6. RQ1 verdicts: the short-lived speed pattern does NOT hold, because the lines-added gain lasts. Month 0 +815%, month 1 +117%, month 2 +83%, month 3 +49%, month 4 +42%, all clear. Warnings persisting HOLDS, and complexity persisting HOLDS, so the quality pattern is similar to Cursor's. All three verdicts are unchanged when only readable languages are kept, and when lookalikes using other AI tools are removed. On the original sample, unweighted, lines added is "mixed". Sources: results/analysis/rq1_verdicts.csv; rq1_dynamic.csv.

7. Caveat on lines added: before adoption, lines added was below the lookalikes in 2 of 5 months: month −4 −37% and month −3 −24%. This dip means the +138.6% is probably too high. Source: results/analysis/rq1_dynamic.csv; summary.md (pre-trend column).

8. RQ2 (CLAUDE.md size) verdict: not supported (not clear). The size groups, cut at 78 and 143 lines (median 108):
   - small (121 adopters): warnings +16.0%, complexity +32.3%
   - medium (115): warnings +28.5%, complexity +64.9%
   - large (118): warnings +34.2%, complexity +61.7%
   No step between groups is clear. The checks agree: median split not supported (not clear); readable languages not supported (not clear). Source: results/analysis/summary.md (RQ2); rq2_verdicts.csv.

9. RQ2 check using an LLM's label (files rated "Yes" for quality against not "Yes"): it points toward support, but it is not clear. The share rated Yes rises with size: small 52%, medium 71%, large 86%. So label and size overlap. Source: results/analysis/summary.md; rq2_verdicts.csv.

10. RQ3 (model-release windows) verdict: leans against (not clear), meaning later windows do not look better. The three windows:
   - W1, Mar–Sep 2025 (89 adopters): warnings +14.2%, complexity +16.3%, neither clear
   - W2, Sep 2025–Feb 2026 (122): warnings +41.9%, complexity +87.4%
   - W3, Feb–Jun 2026 (143): warnings +13.8%, complexity +43.8%
   The lines-added gain lasts at months 2–3 only in W2. The trend check over adoption month found no clear trend for any outcome. Source: results/analysis/summary.md (RQ3); rq3_verdicts.csv.

11. Main caveats that must not be lost:
   - (a) The lines-added dip before adoption (item 7).
   - (b) No model is observed for most projects. Only 140 of 354 adopters name a model in their commit signatures, so the windows measure when a project adopted, not which model it used. Sources: results/exploration/EXPLORATION.md; data/interim/explore_adopters.csv.
   - (c) Follow-up is about 4 months, against the paper's at least 6.
   - (d) All further analyses (per-line measures, ongoing-project filter, outlier cases) were added after seeing the results: leads for future work, not findings. Source: results/exploration/EXPLORATION.md.

12. Headline: Claude Code adoption brings a larger and longer-lasting rise in code written than Cursor did. Warnings and complexity rise by amounts similar to Cursor's. Neither longer CLAUDE.md files nor later model windows clearly reduce the quality cost.
   The study does NOT measure bugs, correctness, maintainability or scalability. Its quality measures are static-analysis counts from SonarQube, and the further analyses suggest much of the warnings rise tracks code growth. Sources: results/analysis/summary.md; results/analysis_posthoc/per_size.md.
