# Recurring findings

A finding is "consistent" when the same problem is flagged by 2 or more readers in one run, and
"recurring" when it is flagged again in a later run on the SAME report version (same report.tex commit).
The point: repeated agreement on an unchanged text is the strongest sign that a problem is real.
If a later run on a NEW version still flags it, that means the fix did not work.

Counts are runs, not readers. `Max readers` is the largest number of readers (of 3) that flagged it in one run.
Agents only report. Nothing is changed until the author approves it and it goes through edit_list.md.

| Finding (short) | Report commit | Runs flagged | Max readers | Status |
|---|---|---|---|---|
| Verdict words overlap and read as contradictory | ccb4b33, 2a73246 | 2 (one per version) | 3 | fixed in next version, re-check |
| Combined score formula and "51% vs 183%" | ccb4b33, 2a73246 | 2 (one per version) | 3 | fixed in next version, re-check |
| Lines-added numbers hard to reconcile | ccb4b33, 2a73246 | 2 (one per version) | 3 | partly fixed (percent-reading rule added; no month table), re-check |
| Matching score / AUC jargon | ccb4b33, 2a73246 | 2 (one per version) | 3 | fixed in next version, re-check |
| Sample counts and weights | ccb4b33, 2a73246 | 2 (one per version) | 3 | not applied, still open |
| RQ2 opening sentence overlong | ccb4b33, 2a73246 | 2 (one per version) | 3 | not applied (author's own wording) |
| Kappa / rank correlation jargon | ccb4b33, 2a73246 | 2 (one per version) | 3 | partly fixed (rank correlation plain; kappa unchanged), re-check |
| Further Analyses table and "corrects twice" | ccb4b33, 2a73246 | 2 (one per version) | 3 | fixed in next version, re-check |
| Method paragraph overloaded | ccb4b33, 2a73246 | 2 (one per version) | 3 | fixed in next version, re-check |
| Reproduction paragraph footnote and 89 months | ccb4b33, 2a73246 | 2 (one per version) | 3 | fixed in next version, re-check |
| Windows named without dates | ccb4b33 | 1 | 2 | not applied (caption lists dates) |
| Model names and Co-Authored-By unexplained | ccb4b33 | 1 | 2 | fixed in next version, re-check |
| Pre-registration / decision rules / main analysis names | ccb4b33 | 1 | 2 | not applied, still open |
| Warnings and complexity explained in programmer words | ccb4b33 | 1 | 2 | fixed in next version, re-check |

Details: findings/2026-12-09_ccb4b33.md

Run 2 should use the new report commit. A finding that shows up again there means the fix did not work.
Not applied: RQ2 opening sentence (author's wording), windows-with-dates in figures, lines-added-by-month table.

Run 2 (2a73246): items above with 2 were flagged again on the NEW version, so the fix did not work or was not applied. Cleared: warnings and complexity in programmer words, Co-Authored-By. New in run 2: eleven-groupings explanation, 91/125/215 counts, course-instructor sentence, RQ3 'weak support' wording, Fable 5 / Opus 4.8. Details: findings/2026-12-09_2a73246.md

Run 3 (af13296): flagged again by 2+ readers: verdict words, combined score, AUC, Further Analyses table, month numbering, Table 2 counts, 95% range wording, abstract 'same cost' wording, size-twice, pre-registration, kappa, weights. New: 'Windows' as operating system vs windows, three phrases for 'cannot tell apart'. Cleared: group boundaries, 'does not hold' missing, rebound, tool definitions, model names. Details: findings/2026-12-09_af13296.md

## Run 4 (2026-12-16, commit 038ba1e)
All flagged by 3 readers on this new version: verdict words; combined score and 51 vs 183; averaging formula; eleven groupings; adjusts for size twice; AUC; sample counts (147/432/354); cross-references; lines-added numbers; Borusyak not described. Earlier fixes for verdict words, combined score, AUC and sample counts did not hold. Status: open, awaiting author approval.
