# Phase 1: reproduction of He et al. (MSR '26) on the original Cursor data

Run: `pipeline/run_replication.sh DiffInDiffBorusyak` (Docker image `cc-study-r:4.3.3`,
R 4.3.3, 23 packages pinned to the original README versions, snapshot 2024-09-01).
Data: the authors' own `panel_event_monthly.csv` (not re-collected). Estimator: Borusyak et al.
imputation DiD (`didimputation`). Outcomes are log(x+1); percent effect = exp(beta) - 1.

Paper figures below are taken from proposal.tex, NOT yet re-checked against the paper's Table 2.

## Headline comparison

| Quantity | Paper (per proposal) | Ours | Verdict |
|---|---|---|---|
| Static analysis warnings, overall | +30.3% | +30.2% (beta 0.264, 95% CI +17.8% to +44.1%) | matches within rounding |
| Cognitive complexity, overall | +41.6% | +41.6% (beta 0.348, 95% CI +27.5% to +57.3%) | matches |
| Lines added, month of adoption (t=0) | about +281% | +284.7% (beta 1.347, 95% CI +205.7% to +384.1%) | close, 3.7 pp higher; not identical |
| Velocity gain fades after ~2 months | yes | lines added: significant at t=0 and t=1 (+49%), CI includes 0 from t=2 | consistent |
| Warnings persist | yes | significant t=0..5 (+24% to +35%) | consistent |
| Complexity persists | yes | significant t=0..6 (+36% to +50%) | consistent |

Other static effects: commits +2.6% (CI includes 0), duplicated lines density +7.0% (CI includes 0).

## Open item
The 3.7 pp gap on month-1 lines added is unexplained. Candidates: rounding in the paper's text,
a different definition of "first month" (t=0 vs t=1), a different package or dependency version
than the authors used, or ggplot2/R patch-level differences (the latter should not touch estimates).
Check against the paper's exact wording and Table 2 before calling this reproduced.

## Deviations from the authors' package (all also in replication/out/PATCHES.txt)
1. `error = TRUE` added to the setup chunk of a throwaway copy of the notebook, so a failing chunk
   does not stop the knit.
2. A chunk appended to the same copy to export raw estimates to CSV (no change to the model).
3. Package snapshot date 2024-09-01 is my choice (the README gives versions, not a date). All 23
   pinned versions verified at build time.

## Finding: the authors' notebook does not run as pinned
Chunk `compare_activity_all` (and the four robustness figures after it) fail with
`object 'significant' not found` under ggplot2 3.5.1 (README pin) and 3.5.2: `after_scale()` cannot
see a raw data column. Reproduced on a minimal example with no project data. Affects point
fill only, not estimates. Five of six plot PDFs are therefore empty stubs in our output.
ggplot2 4.0.x was NOT validly tested.

## Sensitivity to the package snapshot date (checked)
`pipeline/sensitivity.sh` reran the notebook with the snapshot at 2024-07-15, 2024-09-01 (rerun)
and 2024-10-15; `pipeline/compare_runs.py` compared all 150 dynamic + 5 static estimates.
Result: max |difference| in estimate and std.error is exactly 0 across all runs, including the
rerun of the main date (so the estimator is deterministic). The 23 pinned packages are identical by
construction; the unpinned helper packages differed (26 packages July vs Sept, 34 Oct vs Sept,
e.g. Rcpp, xfun, sandwich, DRDID 1.0.7 -> 1.2.0) with no effect on any estimate.
Month-1 lines added is +284.67% in every run, so the gap to the paper's ~+281% is NOT caused by the
snapshot date or by run-to-run randomness. Scope: this covers helper packages between Jul and Oct
2024 only. It says nothing about whether the README's 23 pinned versions are the ones the authors ran.

## Cross-check against the authors' own rendered notebook (checked)
Their shipped `notebooks/DiffInDiffBorusyak.html` prints the same static-effects table as ours:
all 5 outcomes x (estimate, SE, CI low, CI high) are identical to 3 decimals. So our environment
reproduces THEIR notebook output for the static table. Their HTML prints no dynamic (per-month)
numbers, so the month-1 lines-added estimate (ours: beta 1.347 = +284.7%) cannot be compared directly.
The string "281" does not appear in their README, notebooks (.Rmd/.html) or scripts, so the paper's
~+281% could not be traced to any file in the package. Next step: read how the paper defines it.
