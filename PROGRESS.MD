## Done
- Phase 1 (commit bbf9d9c): reproduced He et al. on the authors' Cursor data in a pinned Docker
  image (R 4.3.3, 23 packages). Table 2 is reproduced EXACTLY: all five outcomes, estimate and
  standard error to four decimals (warnings +30.27% vs paper +30.26%, complexity +41.63% vs +41.64%).
  Details: results/paper_vs_ours.md.
- Remaining gap, DECIDED: report as measured, do not investigate further. Three month-level figures
  from the paper's Figure 3 differ: lines added t=0 +284.7% vs +281.3% (3.4 pp, about 0.075 standard
  errors), lines added t=1 +49.1% vs +48.4%, commits t=1 +13.8% vs +14.5%. Cause not identified;
  no conclusion depends on it. Ruled out: month definition (t=0 is the paper's "first month"),
  percent formula, package snapshot date, run-to-run randomness, bias-corrected back-transform.
- Snapshot-date sensitivity check (pipeline/sensitivity.sh): 3 dates, all 155 estimates identical.
  The authors published no Docker image or R lock file, so their helper-package versions are unknown;
  this check shows that unknown does not affect our results (scope: Jul to Oct 2024 snapshots).
- Found: the authors' notebook does not run as pinned (ggplot2 3.5.x `after_scale()` error, affects
  plot fill only). Their rendered HTML static table matches ours to 3 decimals.
- RQ3 pre-registration (prereg/rq3_windows.md) and Addendum 1 (review confirmations), committed.
  Progress slides committed.
- SonarQube 25.4 community image pulled (logs/sonarqube_pull.log).
- references/he2026_claims.md: the paper's key numbers and design facts, quoted with section numbers.
  CLAUDE.MD now points to it. (references/ and edits to CLAUDE.MD, results/ not yet committed.)

## Next
1. Review the diffs and commit: CLAUDE.MD, PROGRESS.md, results/paper_vs_ours.md, references/.
2. Plan, then run, the SonarQube pilot on 5 repos to measure scan time per repo-month. This is the
   critical path: it sets the sample size and the W4 budget (Addendum 3).
3. Write the RQ2 pre-registration (feature thresholds, groups, decision rule) before any outcome exists.
4. Write Addendum 2 (continuous-trend regression, rq3 section 8.1) before any outcome exists.
5. Decide how RQ1 compares Claude Code effects with the Cursor ones (method not chosen yet).
6. Plan adopter and control collection (resumable, cached API responses, counts logged at each filter).
   data/raw and data/interim are still empty.
7. After the pilot, decide whether the schedule slip (data collection was due Nov 2-15) triggers the
   fallback: smaller sample, RQ3 descriptive.

## Open questions
- Follow-up length: the paper requires at least 6 months of observations before and after adoption;
  the proposal and RQ3 pre-registration use at least 4 months of follow-up. Keep 4 and state the
  deviation (plus a sensitivity check at 6 if enough repos qualify), or change? Research decision, mine.
- Control contamination: the paper kept controls with other AI tools and ran robustness subsets;
  the proposal excludes controls with agent config files or Claude commit trailers. Defend or align.
- Sample size for scanning is unset until the SonarQube pilot gives scan time.
- The "How to run" section in CLAUDE.md is still unfilled; the replication now runs, so it can be.
- Not read yet in the paper: Section 3.4 and 4.2 (velocity-quality panel analysis, stretch goal),
  the discussion, and the appendix.
