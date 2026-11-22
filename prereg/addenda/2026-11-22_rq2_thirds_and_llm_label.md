# Dated note 10 (2026-11-22): RQ2 main test becomes three size groups; median split and an LLM label become checks

Written before any RQ2 outcome has been computed or looked at. No Claude Code outcome (warnings, complexity, commits)
has been estimated for any group. Changes sections 5, 6 and 7 of `prereg/rq2_config_size.md`.

## Why
- The sample grew to 432 adopters (dated notes 4, 6, 7, 8). Section 3 of the ruleset allowed a finer split "if the
  final sample is large enough for at least 50 treated repositories per group". Thirds give about 144 per group.
- Three groups answer both questions the author cares about: whether longer files do better (large vs small), and
  how the effect changes with size (small → medium → large). Two groups answer only the first.
- The author was unsure about two vs three groups when the ruleset was locked; the choice was revisited once the
  final sample size was known, not after seeing results.
- The hand check (section 7 item 4; `pipeline/handcheck_agreement.py`) showed size tracks "gives quality
  instructions" only roughly: 76% of files above the median size were rated Yes, against 52% below. A direct
  label of the content is added as a check for that weakness.
- Rejected: four or more groups (smaller groups, neighbouring groups too alike to tell apart); a size-by-size line
  (assumes a straight-line link, sensitive to a few extreme projects); a combined size-and-content score (weights
  would be made up); rubric v2 (written and withdrawn the same day, never used).

## Main test (replaces section 5 "Two groups")
- Three equal-sized groups, "small", "medium" and "large", cut at the 33.3rd and 66.7th percentiles of instruction
  size among the treated repositories in the final RQ1 analysis panel. A repository exactly on a cut goes to the
  lower group. The cuts, in lines, are computed once from sizes only, recorded, and reported.
- Each group needs at least 50 treated repositories; otherwise the rule in section 5 applies (description only).

## Decision rule (replaces section 6 "Supported" and "Strongly supported")
Same estimator and outcomes as before, fitted separately for each group. Lower is better for both outcomes.
The verdict compares the large group with the small group; the medium group is used only for the shape.

Golf total: a third outcome, log(warnings + 1) + log(complexity + 1) per project-month, estimated with the same
estimator, so its range accounts for the two outcomes moving together. It weights 1% of warnings the same as 1% of
complexity, a stated choice (the paper treats the two as equal main quality outcomes, on a similar scale).

| Label | Large vs small |
|---|---|
| Supported | lower on both warnings and complexity |
| Leans supported | lower on one, higher on the other, and a lower golf total |
| Leans against | lower on one, higher on the other, and a higher golf total |
| Not supported | higher on both, or no lower on either |

Each label is tagged "clear" or "not clear":
- Supported / not supported: clear if the 95% range of the gap (large minus small) excludes zero for BOTH outcomes.
  ("Supported, clear" is the old "strongly supported".)
- Leans supported / leans against: clear if the 95% range of the golf-total gap excludes zero.
- The gap range uses sqrt(SE_large^2 + SE_small^2). It is approximate: matched controls can be shared between
  groups, which makes this range slightly too wide (cautious).
- (Added 2026-11-22 by the author: a small rise on one outcome should not make a large drop on the other read as
  a plain failure; the golf total says which way a mixed result leans.)

Shape (descriptive, no verdict): for each outcome and the golf total, each step (small → medium, medium → large)
is called "lower", "higher" or "no clear difference", using the same gap range (a step is lower or higher only if
its range excludes zero). Reported with these words only.

## Checks (reported next to the main test; they do not change its verdict)
Each check uses the same labels and clear/not clear tags as the main test, and
reports the golf total.
1. **Median split:** the originally locked two-group test (shorter vs longer half), read with the same labels.
2. **LLM label:** every adopter's instruction text (the same combined text as instruction size, at the adoption
   commit) is rated by an LLM with `llm_rating/rubric.md` (rubric v1, unchanged). Groups: Yes vs not-Yes
   (Partly and No together). Same estimator, outcomes and labels, with "Yes" in place of "large" and "not-Yes" in place of "small".
   - Rated in fresh Claude Code sessions, about 50 files per batch, with no outcome data and no human ratings
     in the session. A script splits the batches, checks every file got exactly one rating, and joins them.
   - The 50 hand-check files are rated again with everyone else, so all labels come from the same procedure.
   - Done before Dec 1, before any outcome is estimated. If either group has fewer than 50 adopters, this check
     is reported as a description only.
   - Reading: if the main test and this check agree, the report says the result holds for both length and
     content; if they differ, both are reported and the main test's verdict stands.
3. Already planned (dated note 7): each group's window mix, and the result on the original 800-page sample.
4. Analysed languages only: see dated note 11.

## Also reported
The hand-check metrics from `pipeline/handcheck_agreement.py` (rubric v1, human round 3 vs LLM): agreement, kappa
with its 95% range, agreement on Yes and on not-Yes files, the who-said-what table, and size vs keyword score.
