# E5: per-size check without adopters with a code-size jump (ADDED AFTER SEEING RESULTS; dated note 21)

Adopters left out for a jump: 120 of 354.
Same sample as the main RQ1 run: 234 adopters, 684 lookalikes, 9718 rows.
Months with 0 lines of code (no per-size value, left out of the per-size outcomes only): 1325.
Window weights: W1 0.68, W2 0.66, W3 1.46.

| Outcome | Overall effect [95% range] | Month 0 | Month 1 | Month 2 | Month 3 | Months -6 to -2 excluding zero |
|---|---|---|---|---|---|---|
| Project size (lines of code) | +6.1% [-7.2, +21.4] | +2.2% [-9.8, +15.9] | +6.5% [-7.9, +23.2] | +10.8% [-4.4, +28.4] | +9.5% [-6.2, +27.8] | 0 of 5 |
| Warnings per 1,000 lines | -2.6% [-8.2, +3.3] | -2.8% [-8.2, +2.9] | -2.5% [-8.0, +3.4] | -2.3% [-8.0, +3.8] | -2.4% [-8.3, +3.9] | 0 of 5 |
| Complexity per 1,000 lines | +4.4% [-1.6, +10.8] | +4.0% [-1.5, +9.8] | +5.4% [-0.3, +11.4] | +4.3% [-2.1, +11.2] | +4.5% [-2.1, +11.5] | 0 of 5 |
