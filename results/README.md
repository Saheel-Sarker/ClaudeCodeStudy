# Analysis outputs: what each file holds

Built by `pipeline/r/run_analysis.R` (run through `pipeline/run_all_analysis.py`). The real run writes to
`results/analysis/`; the test run on made-up data writes to `data/test/out/`. Files are values only: tables and figures
are built from them elsewhere. Never edit these files by hand.

## Common columns
| Column | Meaning |
|---|---|
| `outcome` | `commits`, `lines_added`, `quality_warnings` (warnings), `cognitive_complexity` (complexity), `duplicated_lines_density`, `golf` (warnings + complexity, dated note 10) |
| `estimate`, `std.error` | effect on the log scale and its standard error (the "wobble") |
| `pct` | effect in percent: 100 × (exp(estimate) − 1). "+30" = 30% more than expected without Claude Code |
| `pct_lo`, `pct_hi` | ends of the 95% range, in percent |
| `horizon` | months since adoption: 0 = adoption month; negative = before adoption |
| `check` | `main` for the main test, otherwise the name of the check (for example `readable languages only`) |
| `n_treated` | number of adopters in that group |
| `clear` | TRUE if the gap is bigger than its wobble (95% range excludes zero); FALSE = "not clear"; empty = not applicable |

Labels (`label`, RQ2 and RQ3; dated notes 10 and 13): `supported`, `leans supported`, `leans against`, `not supported`,
or `description only (...)` when a group has fewer than 50 adopters.

## Files
| File | Feeds | Columns beyond the common ones |
|---|---|---|
| `summary.md` | reading the results | every verdict in words, with the rule applied |
| `sample_log.csv` | methods text | `step`, `n`, `note`: counts at each filter (full-scan rule of dated note 7) |
| `rq1_static.csv` | Table 1 | `n_leads`, `n_leads_excl0` (pre-adoption months −6..−2 and how many exclude zero), `pretrend_ok` (TRUE if none do) |
| `rq1_vs_cursor.csv` | Table 1 | `c_est`, `c_se` (Cursor, paper Table 2), `pct_claude`, `pct_cursor`, `cursor_pct_lo/hi`, `gap`, `gap_lo`, `gap_hi` (log scale), `gap_pp` (percentage points), `result` (`differs: Claude Code higher/lower`, `cannot be told apart`) |
| `rq1_verdicts.csv` | Table 1, last column | `verdict` per outcome: `holds`, `mixed`, `does not hold`, `not shown` |
| `rq1_dynamic.csv` | appendix | monthly effects −6..4 for all outcomes and checks |
| `rq1_months.csv` | Figure 1 | `study`: `claude_code`, `cursor_reestimated` (dated note 12, true month counter), `cursor_printed` (paper's printed numbers; only `pct`) ; horizons −6..3 |
| `rq2_setup.csv` | RQ2 setup text | `item`, `value`, `note`: thirds cuts, median, per-group counts, median and range of lines, pointer-only and auto-generated counts, keyword score, window mix, size vs project size |
| `rq2_groups.csv` | Table 2, Figure 2 | `group` (`small`/`medium`/`large`; `shorter`/`longer` for the median split; `not Yes`/`Yes` for the LLM label), `rq` |
| `rq2_verdicts.csv` | Table 2 verdict, checks | `comparison`, `label`, `clear`, `gap_warnings`, `gap_complexity`, `gap_golf` (log scale, last group minus first), `gap_golf_lo/hi`, `golf_pct_first/last` |
| `rq2_shape.csv` | Figure 2 text | `step` (`small to medium`, `medium to large`), `gap`, `gap_lo`, `gap_hi`, `word` (`lower`, `higher`, `no clear difference`) |
| `rq3_groups.csv` | RQ3 table and figure | `group` = window (`W1`, `W2`, `W3`, or merged) |
| `rq3_verdicts.csv` | RQ3 verdict | as `rq2_verdicts.csv` (comparison W3 vs W1) |
| `rq3_shape.csv` | RQ3 figure text | as `rq2_shape.csv` (W1 to W2, W2 to W3) |
| `rq3_velocity.csv` | RQ3 velocity | `window`, `lines_h2`, `lines_h3` and their `_se`, `gain_lasts` (TRUE if both months exclude zero) |
| `rq3_trend_groups.csv` | RQ3 trend check | `group`, `mid_month` (months since 2025-03), effects per adoption-month group |
| `rq3_trend.csv` | RQ3 trend check | `slope_per_year`, `lo`, `hi` (log points per year), `result` |
| `checks.csv` | shared checks table (dated note 14) | `check`, `RQ1`, `RQ2`, `RQ3`: one short result per cell, or `not applicable` / `not run: ...` |
