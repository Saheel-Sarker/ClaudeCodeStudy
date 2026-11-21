# Dated note 7 (2026-11-21): one shared sample for all three RQs; scan until Dec 1, analyse once

Status: DRAFT until committed. Applies to dated note 4 (`2026-11-20_sample_topup_and_trend.md`, section 2, which kept
RQ1 and RQ2 on the original 800-page sample), dated note 6, `prereg/rq1_comparison.md` and `prereg/rq2_config_size.md`.
Written before any outcome exists: no commits, lines added, warnings, complexity or duplication value has been computed
for any Claude Code repository. Seen when writing: counts only (eligible adopters per window, matched adopters W1 63,
W2 75, W3 216) and scan speed. Decided by the author on 2026-11-21.

## 1. One sample
All three RQs use the same sample: every adopter (with its lookalikes) scanned by the cutoff in section 3, from the main
draw, the W1/W2 top-up and the W3 extras. Section 2 of dated note 4 ("RQ1 and RQ2 use only the original sample") is
replaced by this note.

## 2. RQ1 is weighted
The top-up over-represents W1 and W2 on purpose, so RQ1 (the overall effect) weights each treated repository by
(its window's share of eligible adopters in the count pass) / (its window's share of treated repositories in the RQ1
analysis panel), using the count pass's estimated eligible adopters per window (1,900-page summary, W1 to W3). Lookalikes
take weight 1 (they are not oversampled by window). The estimator's weight argument (`wname` in did_imputation) carries
the weights; nothing else in the specification changes.
- Shown alongside, as a check: the same analysis on the original 800-page sample only, unweighted.

## 3. Scanning until Dec 1, one analysis
- Scanning continues until 2026-12-01 23:59 local time for every part of the queue. If the queue runs out before then,
  further result pages are drawn in the same seeded order, and their eligible W1-W3 adopters are matched and scanned until
  the cutoff (W4 rule unchanged).
- An adopter is used only if it and at least one lookalike were scanned in full by the cutoff.
- No outcome is computed before the cutoff. The analysis (`pipeline/run_all_analysis.py`) runs once, after it. Checks that
  use no outcome (adoption-date charts, the RQ2 hand check, counts) may be run before.

## 4. RQ2
RQ2 uses the shared sample, unweighted (it compares groups within the sample). The median split stays the main test as
locked. Reported alongside: each group's window mix, and the RQ2 result on the original 800-page sample only.

## 5. RQ3
Unchanged: windows from the shared sample; the merge rule applies to the final counts.

## 6. Changes after commit
Any change is a further dated note committed before the outcomes it affects exist. A design-review cut-off of 2026-11-27 is
intended: after it, only changes that fix something broken.
