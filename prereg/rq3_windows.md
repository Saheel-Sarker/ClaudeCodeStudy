# RQ3 pre-registration: model-release windows

Status: DRAFT until committed. Once committed, this file is never edited; any change is a
dated addendum in `prereg/addenda/` (see section 9).
Project: CISC 834, Claude Code adoption effects (replication of He et al., MSR '26).
Items marked **REVIEW** are the author's judgment calls to confirm before committing.

## 1. What RQ3 asks
Do repositories that adopt Claude Code in later model-release windows show smaller quality
degradation, or velocity gains that last beyond the original two months?
The model a repository actually uses is not observed, so windows are a proxy for "which models
existed when the repository adopted". Results are reported as associations, not effects of models.

## 2. What had and had not been seen when this was written
- Seen: eligibility counts from the feasibility run (9 of 300 sampled repos passed the filters, with their
  adoption dates) and the model names in commit trailers of 9 sampled adopters (descriptive only).
- Not seen: any Claude Code outcome (commits, lines added, warnings, complexity, duplication) for
  any repository, in any window. None has been computed.
- The Cursor replication results (Phase 1) concern a different population and played no part in
  choosing these windows.

## 3. Release dates the cutoffs are based on
Retrieved 2026-11-05 from Anthropic's pages ([Claude Platform release notes](https://platform.claude.com/docs/en/release-notes/overview),
[models page](https://www.anthropic.com/news/models), [Opus 4.5](https://www.anthropic.com/news/claude-opus-4-5),
[Opus 4.7](https://www.anthropic.com/news/claude-opus-4-7)).

| Date | Release |
|---|---|
| 2025-05-22 | Claude 4 (Opus 4, Sonnet 4) |
| 2025-08-05 | Opus 4.1 |
| **2025-09-29** | **Sonnet 4.5 (cutoff 1)** |
| 2025-11-24 | Opus 4.5 |
| **2026-02-05** | **Opus 4.6 (cutoff 2)**; Sonnet 4.6 on 2026-02-17 |
| 2026-04-16 / 2026-05-28 | Opus 4.7 / Opus 4.8 |
| 2026-06-09, 06-30, 07-24 | Fable/Mythos 5, Sonnet 5, Opus 5 (after the main adoption window) |
| 2026-09-22 / 2026-09-28 | Opus 5.5 / Sonnet 5.5 (after the main adoption window) |

Only the two bold cutoffs decide assignment. **REVIEW:** spot-check both against the release notes before
committing. A Claude Code general-availability date was not found and is not used.

## 4. Main windows
Adoption date = author date of the first commit that touches the repository's shallowest
`CLAUDE.md` (as computed in `Feasibility.py`). A window includes its start date and excludes the next window's start.

| Window | Adoption dates | Models available at adoption |
|---|---|---|
| W1 | 2025-03-01 to 2025-09-28 | Claude 3.7, Claude 4 / 4.1 |
| W2 | 2025-09-29 to 2026-02-04 | Sonnet 4.5, Opus 4.5 |
| W3 | 2026-02-05 to 2026-06-01 | Opus 4.6, 4.7, 4.8 |

Eligibility, matching and outcome definitions are exactly those of RQ1; this document changes none of them.
Follow-up months are calendar-month differences (as in `Feasibility.py`); main outcome cutoff 2026-10-01
with at least 4 months of follow-up. Repositories are assigned by adoption date only, even though their
follow-up may run past later releases.

## 5. Conditional exploratory window W4 (Claude 5 era)
- Adopters from 2026-06-02 to 2026-09-30, **at least 1 month** of follow-up, outcome cutoff **2026-11-01**
  (so it can include Opus 5.5 from 2026-09-22). Estimated at horizons 0 and 1 only. **REVIEW:** the separate
  cutoff and the 1-month rule are my proposals.
- Always labelled exploratory. Never pooled with W1 to W3 and never used to support a persistence claim.
- Scanned only if (a) the Phase 3 enumeration finds at least 50 eligible adopters for it and (b) the
  scan-time budget allows. The budget is set after the SonarQube pilot in a dated addendum committed
  **before any outcome is computed**.

## 6. Merge rule
Applied once, to the count of treated repositories in the final RQ1 analysis panel (after filters
and matching), before any per-window outcome is estimated. Threshold: **50** treated repositories per window
(**REVIEW:** my judgment; the original study had 166 to 635 per cohort). A window below 50 merges into
its chronological neighbour (W1 and W3 into W2; with a tie, the earlier). If W2 itself is below 50, all
three merge and RQ3 is reported only as the continuous trend check in section 8.

## 7. Estimation and decision rules
Same estimator and specification as RQ1 (Borusyak et al. imputation), fitted separately per window.
- **Quality (primary):** static effect on static-analysis warnings and on cognitive complexity,
  reported as exp(beta) - 1 with 95% CIs. "Smaller degradation in later windows" is supported if the W3
  point estimate is below W1 for **both** outcomes. It is "strongly supported" only if the 95% CI of the
  W3 minus W1 difference excludes zero for both. The CI uses sqrt(SE1^2 + SE2^2); this is approximate
  because matched controls can overlap across windows, so it is reported as descriptive.
- **Velocity (primary):** "gain lasts beyond two months" means the lines-added dynamic estimate has a 95% CI
  excluding zero at both horizons 2 and 3. **REVIEW:** my operationalisation of the proposal's wording.
- A result that fails these rules is reported as such, not reinterpreted.

## 8. Secondary checks (reported whether or not they agree with the windows)
1. **Continuous trend:** do the per-window or per-adoption-month cohort effects trend with adoption month (months since
   2025-03-01)? The exact regression is specified in an addendum before outcomes exist.
2. **Trailer validation (descriptive):** among commits in the first 4 months after adoption, how often
   `Co-Authored-By` trailers name a model, and which models, per window. Never used to move a cutoff.

## 9. Changes after commit
Any change (a cutoff, a rule, a threshold) is a dated addendum committed before the outcomes it affects
exist. A change made after outcomes exist is labelled **post hoc** in the report and not presented as pre-registered.

## 10. Known limitations
- The model is unobserved; windows are a proxy and results are associations.
- Window, calendar time, Claude Code feature changes, repository maturity and adopter mix move together.
- Follow-up straddles later releases (trailers show newer models appearing in earlier adopters' history).
- No adopter in W1 to W3 started on a Claude 5 model. W4 is exploratory and short.
- Only about half the sampled repositories name a model in trailers, so validation covers a subset.
