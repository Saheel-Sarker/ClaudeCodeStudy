# Recurring findings

A finding is "consistent" when the same problem is flagged by 2 or more readers in one run, and
"recurring" when it is flagged again in a later run on the SAME report version (same report.tex commit).
The point: repeated agreement on an unchanged text is the strongest sign that a problem is real.
If a later run on a NEW version still flags it, that means the fix did not work.

Counts are runs, not readers. `Max readers` is the largest number of readers (of 3) that flagged it in one run.
Agents only report. Nothing is changed until the author approves it and it goes through edit_list.md.

| Finding (short) | Report commit | Runs flagged | Max readers | Status |
|---|---|---|---|---|
| Verdict words overlap and read as contradictory | ccb4b33 | 1 | 3 | open, not yet fixed |
| Combined score formula and "51% vs 183%" | ccb4b33 | 1 | 3 | open |
| Lines-added numbers hard to reconcile | ccb4b33 | 1 | 3 | open |
| Matching score / AUC jargon | ccb4b33 | 1 | 3 | open |
| Sample counts and weights | ccb4b33 | 1 | 3 | open |
| RQ2 opening sentence overlong | ccb4b33 | 1 | 3 | open |
| Kappa / rank correlation jargon | ccb4b33 | 1 | 3 | open |
| Further Analyses table and "corrects twice" | ccb4b33 | 1 | 3 | open |
| Method paragraph overloaded | ccb4b33 | 1 | 3 | open |
| Reproduction paragraph footnote and 89 months | ccb4b33 | 1 | 3 | open |
| Windows named without dates | ccb4b33 | 1 | 2 | open |
| Model names and Co-Authored-By unexplained | ccb4b33 | 1 | 2 | open |
| Pre-registration / decision rules / main analysis names | ccb4b33 | 1 | 2 | open |
| Warnings and complexity explained in programmer words | ccb4b33 | 1 | 2 | open |

Details: findings/2026-12-09_ccb4b33.md
