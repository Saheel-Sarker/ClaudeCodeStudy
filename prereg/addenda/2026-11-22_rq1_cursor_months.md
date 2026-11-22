# Dated note 12 (2026-11-22): RQ1 Figure 1 adds Cursor months 0 to 3, re-estimated from the authors' data

Written before any Claude Code outcome has been computed or looked at. Adds to section 6 of `prereg/rq1_comparison.md`.
Decided by the author on 2026-11-22.

## Why
Our follow-up is 4 months after adoption for every project; the paper's covers about 6 to 12 months. Overall
(static) effects average over the months each study has, so the Table 2 comparison (section 6B) partly compares
different follow-up lengths: a fading speed-up looks larger in a short window, and a cost that builds over time
looks smaller. Month-by-month effects do not have this problem: month 2 in one study is month 2 in the other.
The paper prints month figures only for commits and lines added (months 0 and 1), so a like-for-like comparison of
warnings and complexity is impossible with printed numbers alone.

## Change
- Figure 1 shows, for all five outcomes, our monthly effects for months 0 to 3 next to Cursor's months 0 to 3,
  re-estimated by us from the authors' data (`pipeline/r/cursor_months.R`): same data preparation and specification
  as the R1.1 reproduction, with the true month counter (dated note 5). Labelled "He et al. data, re-estimated".
- Comparison by eye only: no gap test for monthly effects (unchanged from section 6, to avoid many extra tests).
- Table 1 is unchanged: the Cursor side still uses only numbers printed in the paper (section 6A), and the static
  gap test (section 6B) still applies, with a note that the two studies average different follow-up lengths.
- The script also re-estimates the months with the authors' YYYYMM encoding, to show how far the counter fix moves
  the paper's Figure 3. That comparison is about the original code, not about Claude Code.

## What is not allowed
The re-estimated Cursor months never replace the paper's printed numbers in Table 1, and no RQ1 verdict uses them.
