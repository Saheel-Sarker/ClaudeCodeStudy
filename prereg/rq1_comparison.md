# RQ1 ruleset (pre-registration): does the Cursor pattern hold, and how do we compare with Cursor?

Status: DRAFT until committed. Once committed, this file is never edited; any change is a dated addendum
in `prereg/addenda/` (same procedure as `prereg/rq3_windows.md`, section 9).
Project: CISC 834, Claude Code adoption effects (replication of He et al., MSR '26).
The three items first marked REVIEW were confirmed by the author on 2026-11-18 (marked "Confirmed" below).
Written 2026-11-18. This is step R1.3 in PROGRESS.md.

## 1. What RQ1 asks
For repositories adopting Claude Code, do the original findings hold (a velocity gain that fades after
about two months, and persistent increases in static analysis warnings and code complexity)? How do the
effect sizes compare with the Cursor cohort? (Wording from the proposal.)

## 2. What had and had not been seen when this was written
- Seen: the paper's published numbers; our own reproduction of the paper on the authors' Cursor data
  (step R1.1, `results/paper_vs_ours.md`); feasibility counts of eligible repositories.
- Not seen: any Claude Code outcome (commits, lines added, warnings, complexity, duplication) for any
  repository. None has been computed.

## 3. Where each rule comes from
The paper gives no formal rule for "fades", "persists" or "comparison". It only describes what it saw.
The rules below are the author's closest reading of those descriptions, and the report will say so.

| Rule | Basis in the paper (`references/he2026_claims.md`) | What is our own choice |
|---|---|---|
| Estimator, outcomes, log(x+1), percent = exp(beta) - 1 | Sections 3.3 and 4.1, Table 2 | none: same as the R1.1 reproduction. Confirmed by the author 2026-11-18: the same specification is used on the new data; if an input cannot be built, a dated addendum is written before any outcome exists |
| Velocity gain "exists" at months 0 and 1 | Section 4.1.1: "The only significant development velocity gain is in the first two months" | the test: 95% CI above zero |
| Velocity gain "fades" | Same sentence; our reproduction shows the CI includes 0 from month 2 | using months 2 and 3 as the check, and the "mixed" category |
| Warnings and complexity "persist" | Section 4.1.2: "persists beyond the initial adoption period" | the test: months 2 and 3 |
| Comparison with Cursor (section 6) | The paper does not compare; it is a replication target | the whole method |

## 4. Estimation
Same estimator and specification as the R1.1 reproduction: Borusyak et al. imputation, outcomes log(x+1),
effects reported as exp(beta) - 1 with 95% CIs. Horizon 0 is the first month after adoption, as in the paper.

## 5. Does the pattern hold? (decision rules, applied as written)
**Velocity, using lines added only.** Commits are shown for description and get no verdict.
- HOLDS: 95% CI above zero at horizons 0 and 1, and CI includes zero at both horizons 2 and 3.
- MIXED: CI above zero at 0 and 1, and CI excludes zero at exactly one of horizons 2 and 3.
- DOES NOT HOLD: CI above zero at 0 and 1, and CI excludes zero at both 2 and 3 (the gain lasts).
- NOT SHOWN: CI includes zero at horizon 0 or 1. With a smaller sample this means "not shown", not "absent".

**Quality, for warnings and complexity separately.**
- HOLDS: the overall (static) effect is above zero with the 95% CI excluding zero, AND the monthly effect is
  above zero with the CI excluding zero at both horizons 2 and 3.
- MIXED: the static effect is above zero with the CI excluding zero, but the monthly CI excludes zero at
  at most one of horizons 2 and 3.
- NOT SHOWN: the static CI includes zero, or the effect is below zero.

Duplicated lines density: shown for description only (the paper found it insignificant). No verdict.
No single combined verdict is given. Each item above is reported on its own.
A result that fails these rules is reported as such, not reinterpreted.

## 6. Comparison with Cursor
- **A. Side by side.** A table with the Cursor and Claude Code numbers for all five outcomes: estimate,
  standard error, percent change and 95% CI. The Cursor side uses ONLY numbers printed in the paper:
  the static numbers from Table 2 (estimate and standard error; the paper's "+/-" values are one
  standard error expressed in percent, not a 95% CI, so we compute the 95% CI ourselves as
  estimate +/- 1.96 x standard error, then exp - 1), and the four month-level figures in Section 4.1.1 (commits and lines
  added, first and second month). The paper shows the other months only in a chart, so they are not
  compared numerically; for them we quote the paper's written statements. Our own reproduction (R1.1) is
  not used on the Cursor side. Confirmed by the author 2026-11-18.
- **B. The gap, for the five static outcomes only.** gap = our beta minus Cursor beta (log scale);
  SE of the gap = sqrt(SE_ours^2 + SE_cursor^2); 95% CI = gap +/- 1.96 x SE of the gap
  (the standard textbook formula for two independent estimates; it is not from the paper, which does not
  compare studies, and it is the same idea as in RQ3 section 7). Also report the gap
  in percentage points (percent change ours minus percent change Cursor) for readability.
  - If the gap's CI excludes zero: reported as "differs", with the direction.
  - If it includes zero: reported as "cannot be told apart". Never reported as "the same" or "matches".
  - Monthly horizons are shown side by side (A) with no gap test, to avoid many extra comparisons.
  - Five outcomes, no correction for multiple comparisons; the gaps are descriptive.
  - The two samples are treated as independent (different repositories and periods). Matched controls may
    overlap, so the CI is approximate. If the two studies do share repositories, the estimates move
  together and the true CI of the gap is narrower, so this approximation errs on the cautious side.
  Confirmed by the author 2026-11-18.

## 7. Known limitations
- Our design differs from the paper's: 4 months of follow-up instead of 6, a sample of adopters instead of
  all of them, a later period, and a different tool. A gap can come from these differences, not only from
  Claude Code.
- A smaller sample gives wider CIs, so many gaps will land in "cannot be told apart".
- The rules in section 5 are our reading of loose wording in the paper.

## 8. Changes after commit
Any change (a rule, a threshold) is a dated addendum committed before the outcomes it affects exist. A
change made after outcomes exist is labelled **added after seeing results** (post hoc) in the report and not presented as locked in advance.
