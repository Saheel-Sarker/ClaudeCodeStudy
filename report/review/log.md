# Review log

One row per run of the panel. Scores are the judges' totals per reader, out of 2 x number of key items.

| Date | Report commit | Key items | Reader A | Reader B | Reader C | Judge agreement | Confusion spots flagged by 2+ readers | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-09 | 01573a2 | -- | -- | -- | -- | -- | -- | Baseline single fresh-eyes read (one reader, no key): summary correct, could not follow matching or verdict rules; 40 spots, fixed in ccb4b33. |
| 2026-12-09 | ccb4b33 | 12 | 13 / 11 | 16 / 13 | 10 / 10 | within 1 grade everywhere | 14 | Run 1. Scores are Judge 1 / Judge 2 of 24. Prompt did not ask for Cursor numbers or sample size, so items 1, 2, 4 are low by design; fix the prompt before comparing runs. |
| 2026-12-09 | 2a73246 | 12 | 18 / 19 | 18 / 19 | 12 / 16 | within 1 grade on 11 of 12 items (A, B), 4 grade-gaps on C | 16 | Run 2. J1 / J2 of 24. Prompt fixed (8 sentences, Cursor facts, sample size). On the 9 comparable items scores are roughly flat (J1 +2/-1/-1, J2 +4/+2/+2). Fixes that were applied cleared (programmer words, Co-Authored-By); unapplied or partly applied findings persist. |
| 2026-12-09 | af13296 | 12 | 17 / 17 | 18 / 18 | 16 / 15 | no WRONG grades; items 6 and 7 now correct for most readers | 0 | Run 3. J1 / J2 of 24. Roughly flat vs run 2; remaining misses are summary-length limits. Same set of clarity findings persists (verdict words, combined score, AUC, Further Analyses table, month numbering). Details: findings/2026-12-09_af13296.md |
| 2026-12-16 | 038ba1e | -- | -- | -- | -- | not run (no judges) | 11 flagged by all 3, 8 by 2 | Run 4, readers only, after trims and new sections. Summaries all correct. Same clarity themes as runs 1-3 persist: verdict words, combined score, AUC, sample counts, size-adjusted paragraph. Details: findings/2026-12-16_038ba1e.md |
