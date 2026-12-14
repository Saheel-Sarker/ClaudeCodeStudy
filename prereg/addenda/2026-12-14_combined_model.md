# Dated note 22 (2026-12-14): combined model of window, file size and content, ADDED AFTER SEEING RESULTS

Status: written before the model below was run. Suggested by the course instructor at the 14 Dec talk ("windows and
instruction length may be conflicting"); he is relaxed about analyses added after seeing results. Reported in the
report, labelled "added after seeing results", whatever it shows. The locked RQ2 and RQ3 verdicts stay as they are.

Why: a read-only count before this note (window x size group, 354 adopters) showed the two are tangled: window 2 has
50% large files (median 144 lines) against 27% (97) in window 1 and 23% (82) in window 3, and window 2 also has the
largest quality rise. The LLM label (Yes vs not Yes) is not tied to window (66-73% Yes) but is tied to size (52/71/86%).

## Setup (same as the locked analysis)
- Sample: the 354 adopters and 1,032 lookalikes of dated note 7. Unweighted, as in RQ2 and RQ3.
- Outcomes: warnings, complexity, combined score (log(warnings+1) + log(complexity+1)), all log(x+1) as before.
- Groups: window W1/W2/W3 (dated note 4); size thirds cut at 78 and 143 lines (dated note 10); LLM label Yes vs not Yes.

## Step 1: one effect per adopter
Imputation by hand, matching didimputation: fit the untreated model (adopter months before adoption and all lookalike
months; covariates age, ncloc, contributors, stars, issues; repository and month effects) with fixest, predict every
adopter month from adoption on, gap = actual minus predicted. Adopter score = mean gap over its months after adoption.
Test before use: the month-weighted mean of all adopter scores must match didimputation's unweighted overall estimate on
the same full sample, run in the same script, to 0.1 percentage points. If not, stop and report. (Group means will
differ a little from the locked RQ2/RQ3 group estimates, because those refit the untreated model within each group;
both are printed side by side for the record. Fixed before running, on reading run_analysis.R.)

## Step 2: one model on the scores
Least squares, weighted by each adopter's number of months after adoption (so the weighting matches the locked
estimates): score ~ window + size group + label. Reference groups: W1, small, not Yes.
Model A (main): all three. Model B (as the instructor phrased it): window + size group only.
Each coefficient b is reported as 100(e^b - 1): the difference in percent between that group and its reference, holding
the other factors fixed.

## Ranges
Bootstrap: 499 redraws of repositories with replacement (adopters and lookalikes drawn separately, each redrawn
repository a new id), steps 1-2 repeated each time, seed 20261214. 95% range = 2.5th to 97.5th percentiles. Clear = the
range excludes 0. The first stage is refit in every redraw, so its uncertainty is included.

## Reading
- Size: does large vs small change once window and label are held fixed? Same verdict words as RQ2 (lower is better).
- Window: W3 vs W1 and W2 vs W1, holding size and label fixed. Same words as RQ3.
- Label: Yes vs not Yes, holding size and window fixed.
- If the step 1 test fails or a group has fewer than 20 adopters in the window x size table, say so; nothing is dropped.
