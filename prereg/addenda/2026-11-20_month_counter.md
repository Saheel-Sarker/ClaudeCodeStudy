# Dated note 5 (2026-11-20): months are counted with a true month counter

Status: DRAFT until committed. Applies to `prereg/rq1_comparison.md` section 4 ("same estimator and specification as
the R1.1 reproduction"), and through it to RQ2 and RQ3. Written before any outcome exists: no commits, lines added,
warnings, complexity or duplication value has been computed for any Claude Code repository. Decided by the author on
2026-11-20.

## The problem
The authors' notebook (`notebooks/DiffInDiffBorusyak.Rmd`) stores months as YYYYMM numbers (202412) and passes them to
`did_imputation`, which computes event time as month minus adoption month. Across a year boundary this is wrong:
202501 - 202412 = 89, not 1. Checked on the authors' own Cursor data (`pipeline/r/check_month_encoding.R`):
4,407 of 9,346 treated repo-months get impossible event times (more than 24 months). The overall (static) estimates are
identical under both encodings (Table 2 reproduced to 4 decimals either way); the monthly (dynamic) estimates and
pre-trend coefficients change, because months after a New Year are dropped from or misplaced in the horizons.

## The rule
Months are encoded as year x 12 + month for `tname` and `gname`. Everything else in the specification is unchanged.
Reason: it is a correction of date arithmetic, not a change of method; it leaves the paper's overall estimates exactly
as published, and our study window crosses two New Years, so the YYYYMM encoding would scramble the monthly effects
our RQ1 and RQ3 verdicts depend on.

## Reporting
The report states this as a finding about the original code: overall effects are unaffected; monthly effects (the
paper's Figure 3) are affected. The Cursor side of the RQ1 comparison is unchanged (it uses Table 2 and the four
printed month figures only, per the ruleset).

## Changes after commit
Any change is a further dated note committed before the outcomes it affects exist.
