# Phase 1: reproduction of He et al. (MSR '26) on the original Cursor data

Run: `pipeline/run_replication.sh DiffInDiffBorusyak` (Docker image `cc-study-r:4.3.3`,
R 4.3.3, 23 packages pinned to the original README versions, snapshot 2024-09-01).
Data: the authors' own `panel_event_monthly.csv` (not re-collected). Estimator: Borusyak et al.
imputation DiD (`didimputation`). Outcomes are log(x+1); percent effect = exp(beta) - 1
(the paper's Table 2 caption gives the same formula, 100(e^beta - 1)%).

Paper figures below are from Table 2 and Section 4.1 of the paper, quoted verbatim in
`references/he2026_claims.md`. Ours come from `replication/out/*.csv`.

## Summary
Table 2 (the five overall effects) is reproduced exactly: every estimate and standard error
agrees with the paper to the four decimals it prints. Three of the paper's month-level figures
(Section 4.1.1, from Figure 3) differ slightly; the largest gap is 3.4 percentage points. The
cause of those three gaps is not identified. No conclusion depends on them.

## Table 2: overall effects (estimate, standard error, percent change)

| Outcome | Paper | Ours | Verdict |
|---|---|---|---|
| Commits | 0.0260 (0.0429), +2.63% | 0.0260 (0.0429), +2.63% | exact |
| Lines added | 0.2514 (0.1063), +28.58% | 0.2514 (0.1063), +28.58% | exact |
| Static analysis warnings | 0.2644 (0.0511), +30.26% | 0.2644 (0.0511), +30.27% | exact (percent differs only in the last printed digit) |
| Duplicated lines density | 0.0679 (0.0448), +7.03% | 0.0679 (0.0448), +7.03% | exact |
| Cognitive complexity | 0.3481 (0.0538), +41.64% | 0.3481 (0.0538), +41.63% | exact (percent differs only in the last printed digit) |

An earlier version of this file listed warnings as +30.2% and called the match "within rounding".
That came from a rounded beta (0.264). With the unrounded estimate it is +30.27%, in line with
the paper's +30.26% / "30.3%".

## Month-level figures (paper Section 4.1.1, Figure 3)

| Quantity | Paper | Ours | Gap |
|---|---|---|---|
| Commits, first month (t=0) | +55.4% | +55.4% | 0.0 pp |
| Commits, second month (t=1) | +14.5% | +13.8% | -0.7 pp |
| Lines added, first month (t=0) | +281.3% | +284.7% | +3.4 pp |
| Lines added, second month (t=1) | +48.4% | +49.1% | +0.7 pp |

Qualitative patterns also agree: lines added is significant at t=0 and t=1 and its CI includes 0
from t=2 (velocity gain fades after about two months); warnings are significant for t=0..5
(+24% to +35%); complexity for t=0..6 (+36% to +50%).

## Remaining gap (three month-level figures)
Size: in log units the differences are +0.0088 (lines t=0), +0.0048 (lines t=1) and -0.0066
(commits t=1), with mixed signs. For lines added at t=0 the difference is about 0.075 standard
errors (se 0.117; our 95% CI is +205.7% to +384.1%), and about a 1.2% relative difference in the
percentage. An earlier version of this file called the gap 3.7 pp; that was measured against
the proposal's rounded "281", not the paper's 281.3.

Hypotheses checked:
| Hypothesis | Outcome |
|---|---|
| The paper's "first month" is t=1, not t=0 | Ruled out: our t=1 lines added is +49.1%, matching the paper's *second* month (+48.4%) |
| Different percent conversion | Ruled out: Table 2 caption and the authors' `PosterFigures` notebook both use (exp(b) - 1) * 100 |
| Package snapshot date or run-to-run randomness | Ruled out: see the sensitivity section below (identical to the last digit) |
| Bias-corrected back-transform exp(b - se^2/2) - 1 | Not a match (+282.0%), would also break the exact commits t=0 match, and the authors do not use it |
| Different estimator (TWFE, Callaway-Sant'Anna) | Not supported: the paper says Figure 3 is the Borusyak estimate; the authors' TWFE, Callaway and All notebooks (knit in the same image, outputs not kept in the repo) print only overall effects or pre-trend tests, no month-0 values |

Not tested: the paper's Figure 3 numbers may come from a slightly different run, specification
or data snapshot than the shipped notebook; the README's 23 pinned versions may not be exactly
what the authors ran.

Suggested wording for the report: "Our reproduction matches the paper's Table 2 exactly (all
five outcomes, estimates and standard errors to four decimals). Three month-level figures from
Figure 3 differ slightly, by at most 3.4 percentage points (under 10% of a standard error); we
did not identify the cause, and no conclusion depends on it."

## Deviations from the authors' package (all also in replication/out/PATCHES.txt)
1. `error = TRUE` added to the setup chunk of a throwaway copy of the notebook, so a failing chunk
   does not stop the knit.
2. A chunk appended to the same copy to export raw estimates to CSV (no change to the model).
3. Package snapshot date 2024-09-01 is my choice (the README gives versions, not a date). All 23
   pinned versions verified at build time.

## What the authors did and did not publish about their environment
The package ships code, data and a README table of the 23 R package versions (R 4.3.3). It ships
no Docker image and no R lock file (the `poetry.lock` covers the Python data-collection side only),
and the README itself warns that "different R versions and package versions may lead to slightly
different results". The versions of the roughly 174 helper packages those 23 depend on are therefore
unknown. Our image fixes them by package snapshot date and records the full list of what ran in
`replication/out/packages.tsv` (197 packages). Sensitivity to that unknown is tested below.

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
Month-1 lines added is +284.67% in every run, so the gap to the paper's +281.3% is NOT caused by the
snapshot date or by run-to-run randomness. Scope: this covers helper packages between Jul and Oct
2024 only. It says nothing about whether the README's 23 pinned versions are the ones the authors ran.

## Cross-check against the authors' own rendered notebook (checked)
Their shipped `notebooks/DiffInDiffBorusyak.html` prints the same static-effects table as ours:
all 5 outcomes x (estimate, SE, CI low, CI high) are identical to 3 decimals. So our environment
reproduces THEIR notebook output for the static table. Their HTML prints no dynamic (per-month)
numbers, so the month-1 lines-added estimate (ours: beta 1.347 = +284.7%) cannot be compared directly
to the notebook. The string "281" does not appear in their README, notebooks (.Rmd/.html) or scripts;
the paper's +281.3% is stated in its Section 4.1.1 (see `references/he2026_claims.md`).
