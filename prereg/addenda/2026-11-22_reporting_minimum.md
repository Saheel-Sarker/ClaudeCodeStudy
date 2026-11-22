# Dated note 14 (2026-11-22): what is always reported, decided before results

Written before any Claude Code outcome has been computed or looked at. It fixes what the report must show, so that the
choice of what to present cannot depend on which results look good. The report's layout (sections, order, wording)
is not fixed here and lives in `report/`.

## Rule
1. Every item in "The minimum" below is reported in the main text, whatever it shows.
2. Every check listed under "Checks" is reported in ONE shared checks table (a row per check, a column per RQ, a
   short result in each cell), whatever it shows. Checks are discussed in the text only where they change the story,
   but none is left out of the table.
3. Everything else (shapes, extra breakdowns, the full hand-check numbers, per-file tables) may go in an appendix or
   the repository. Moving an item there is allowed; dropping a minimum item or a check is not.

## The minimum
**RQ1** (`prereg/rq1_comparison.md`)
- Verdict for lines added, warnings and complexity: holds / mixed / does not hold / not shown.
- For each of the five outcomes: Claude Code vs Cursor, "differs" or "cannot be told apart" (Table 1), with the
  note that the two studies average different follow-up lengths.
- Pre-trend check result for each outcome.

**RQ2** (`prereg/rq2_config_size.md`, dated note 10)
- Large vs small size group on warnings, complexity and the golf total: supported / leans supported / leans against /
  not supported, tagged clear or not clear.
- The confounder check: how closely instruction size tracks project size (all adopters, and readable languages only).
- The hand check, at least: raw agreement and kappa (Yes vs not-Yes), and the Yes rate above vs below the median size.

**RQ3** (`prereg/rq3_windows.md`, dated note 13)
- Quality: W3 vs W1 on warnings, complexity and the golf total, with the same four labels and tags.
- Velocity: for each window, whether lines added is still clearly up at both months 2 and 3.
- The number of adopters per window (merge rule), and the limit that windows show which models existed, not which
  were used.

## Checks (all in the shared checks table)
- Readable languages only (dated note 11): RQ1, RQ2, RQ3.
- Original sample only, and window weighting where it applies (dated note 7): RQ1, RQ2, RQ3.
- Median split (dated note 10): RQ2.
- LLM label (dated note 10): RQ2.
- Each RQ2 size group's window mix (dated note 7): RQ2, may be in the appendix.
- Trend check (dated note 4, ruleset section 8): RQ3.
