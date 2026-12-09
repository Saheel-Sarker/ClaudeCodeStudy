# Review log

One row per run of the panel. Scores are the judges' totals per reader, out of 2 x number of key items.

| Date | Report commit | Key items | Reader A | Reader B | Reader C | Judge agreement | Confusion spots flagged by 2+ readers | Notes |
|---|---|---|---|---|---|---|---|---|
| 2026-12-09 | 01573a2 | -- | -- | -- | -- | -- | -- | Baseline single fresh-eyes read (one reader, no key): summary correct, could not follow matching or verdict rules; 40 spots, fixed in ccb4b33. |
| 2026-12-09 | ccb4b33 | 12 | 13 / 11 | 16 / 13 | 10 / 10 | within 1 grade everywhere | 14 | Run 1. Scores are Judge 1 / Judge 2 of 24. Prompt did not ask for Cursor numbers or sample size, so items 1, 2, 4 are low by design; fix the prompt before comparing runs. |
