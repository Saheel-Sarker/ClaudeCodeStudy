# Dated note 13 (2026-11-22): RQ3 quality rule uses the same labels and golf total as RQ2

Written before any RQ3 outcome has been computed or looked at. Changes the "Quality (primary)" rule in section 7 of
`prereg/rq3_windows.md`. The velocity rule, windows, merge rule and secondary checks are unchanged.

## Why
Dated note 10 gave RQ2 four labels and a golf total, so that a large gain on one outcome and a small loss on the
other is not read as a plain failure. RQ3's quality rule has the same shape as RQ2's old rule (later window lower on
both outcomes = supported), so the same reasoning applies. Matching keeps the report consistent: every group
comparison is read the same way.

## Rule (replaces section 7 "Quality (primary)")
Same estimator and outcomes, fitted separately per window. Lower is better. The verdict compares W3 with W1;
W2 is used only for the shape.

Golf total: log(warnings + 1) + log(complexity + 1) per project-month, estimated with the same estimator (as in
dated note 10), weighting 1% of warnings the same as 1% of complexity.

| Label | W3 vs W1 |
|---|---|
| Supported | lower on both warnings and complexity |
| Leans supported | lower on one, higher on the other, and a lower golf total |
| Leans against | lower on one, higher on the other, and a higher golf total |
| Not supported | higher on both, or no lower on either |

Each label is tagged "clear" or "not clear", exactly as in dated note 10:
- Supported / not supported: clear if the 95% range of the W3 minus W1 gap excludes zero for BOTH outcomes
  ("supported, clear" is the old "strongly supported").
- Leans supported / leans against: clear if the 95% range of the golf-total gap excludes zero.
- The gap range uses sqrt(SE_W3^2 + SE_W1^2); approximate, because matched controls can be shared across windows.

Shape (descriptive, no verdict): for each outcome and the golf total, each step (W1 → W2, W2 → W3) is called
"lower", "higher" or "no clear difference", using the same gap range.

If the merge rule (section 6) merges windows, the verdict compares the earliest and latest remaining windows; if
all three merge, RQ3 is reported only as the trend check (section 8), as before.

## Unchanged
- Velocity: "gain lasts beyond two months" = lines-added monthly estimate with a 95% range excluding zero at both
  months 2 and 3, per window.
- The checks from dated notes 7 and 11 (window weights, readable languages only) use these same labels.
