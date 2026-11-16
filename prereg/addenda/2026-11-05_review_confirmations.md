# Addendum 1 (2026-11-05): confirmation of the REVIEW items in rq3_windows.md

Status: DRAFT until committed. Applies to `prereg/rq3_windows.md` (commit 585d618, pushed to origin/master).
No Claude Code outcome (commits, lines, warnings, complexity, duplication) has been computed for any
repository at the time of writing. This addendum changes no rule; it records the author's sign-off.

| # | Item (section) | Decision | Basis |
|---|---|---|---|
| 1 | Cutoff dates 2025-09-29 and 2026-02-05 (s3, s4) | Confirmed as written | Author confirmed. |
| 2 | W4 separate cutoff 2026-11-01 and 1-month rule (s5) | Confirmed as written | Author confirmed. |
| 3 | Merge threshold of 50 treated repos (s6) | Confirmed as written | Author accepted; no empirical basis yet. The original study had 166 to 635 per cohort. Any change must come in a further addendum before per-window outcomes exist. |
| 4 | "Gain lasts beyond two months": lines-added 95% CI excludes zero at both horizons 2 and 3 (s7) | Kept as written | Author had no preference and accepted the recommendation. Reason: it needs evidence at two consecutive months, so one noisy month cannot create a "persistence" claim. Its cost is lower power, so a null result will be reported as "not shown", not as "gain faded". |
| 5 | "Smaller degradation": W3 point estimate below W1 for both warnings and complexity (s7) | Kept as written | Same basis as 4. Requiring both outcomes guards against a single lucky metric. A point-estimate comparison is weak evidence, which is why the stronger CI-based label exists. |

Open item, not resolved here: the continuous-trend regression (s8.1) is still to be specified in
Addendum 2, before any outcome exists.
