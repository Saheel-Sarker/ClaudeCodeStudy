# Dated note 21 (2026-12-04): exploration plan, ADDED AFTER SEEING RESULTS

Status: written before any of the analyses below was run. The locked results (C-018) stay the main results. Everything
here is exploration, approved by the course instructor, and is reported in its own section labelled "added after seeing
results", whatever it shows. Each item is run once as written; any later change is logged below with its reason.

Shared setup (as in C-022): the main RQ1 sample (354 adopters, 1,032 lookalikes), the same estimator and covariates.
Per-size outcomes: warnings and complexity per 1,000 lines of code, log(x+1); months with 0 lines of code left out.
Group runs are unweighted, as in RQ2 and RQ3. Outcomes for every group run: lines added, warnings per 1,000 lines,
complexity per 1,000 lines.

## E1. How much Claude wrote (dose)
Share of an adopter's commits in months 0-3 with a Claude Co-Authored-By trailer (data/interim/study_claude_files).
Groups: none (0%); light (above 0, up to the median of the non-zero shares); heavy (above that median). One estimate per
group. Question: does the quality change grow with the share?

## E2. One score per adopter
Imputation by hand, matching the estimator: fit the untreated model (adopter months before adoption and all lookalike
months; repository and month effects plus the covariates) and predict each adopter's months 0-3. Score = mean of
(actual minus predicted) on log complexity per 1,000 lines. Adopters with fewer than 1,000 lines of code at month -1
are left out of the ranking (per-line values are unstable on tiny code bases). Used only to rank and pick cases.

## E3. Best and worst cases
The 10 lowest and 10 highest E2 scores. For each: language, contributors, size, Claude share (E1), lines added, and
what its CLAUDE.md asks for (tests, linting or formatting, type checks, code review or PRs, style rules), read by hand.
Compare the two groups; describe patterns, no tests.

## E4. Refinements
a. Model actually used: adopters grouped by the model named most often in their trailers (months 0-3): "4.5 or
   earlier" vs "4.6 or later"; adopters with no named model left out. One estimate per group.
b. Tighter windows: keep adopters whose months 0-2 all fall inside their window's months (W1 Mar-Sep 2025, W2
   Oct 2025-Jan 2026, W3 Feb-May 2026), i.e. adoption month at most 2 months before the window's last month.
   One estimate per window.
c. Per-size outcomes for the RQ2 size groups (small, medium, large) and the RQ3 windows (W1, W2, W3).

## Changes after writing
- 2026-12-04, after E2: the extreme E2 scores were mostly projects whose code size jumped or fell by at least 1.5
  times between month -1 and month 3 (65% of the top and bottom 10%, against 26% of the rest), i.e. bulk additions or
  deletions rather than ordinary coding. Added E5: re-run the RQ1 per-size outcomes (as C-022) without adopters with
  such a jump (ratio of largest to smallest non-zero lines of code over months -1 to 3 of at least 1.5). Lookalikes
  are kept. Run once.
- 2026-12-04, asked by the author (projects that use GitHub like a drive): added E6. Keep only adopters that look like
  ongoing coding projects, judged before adoption: (1) main language is a programming language (not HTML, CSS, SCSS,
  Markdown, MDX, TeX, Dockerfile, Makefile, Jupyter Notebook); (2) at least 1,000 lines of code at month -1; (3) commits
  in at least 3 of months -6 to -1. Lookalikes are not filtered. Re-run the RQ1 outcomes of C-022 (size, warnings and
  complexity per line) plus lines added, warnings and complexity totals (main model, weighted), and report the jump rate
  (E5 rule) for kept adopters against their lookalikes. Run once.
- 2026-12-04, asked by the author: added E7. Re-run E1 (dose), E4a (model used) and E4c (RQ2 size groups and RQ3
  windows, per-size outcomes) on the E6 adopters only (ongoing coding projects, 169), same setup as explore.R. E2, E3,
  E4b and E5 are not repeated. Run once; groups under 50 adopters are description only.
