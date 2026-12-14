# Combined model (dated note 22, added after seeing results)

- adopters: 354; lookalikes: 1032; bootstrap redraws: 499
- size cuts: 78 and 143 lines; adopters with window, size and label: 354

Window x size (adopters):
| window | small | medium | large |
|---|---|---|---|
| W1 | 31 | 34 | 24 |
| W2 | 25 | 36 | 61 |
| W3 | 65 | 45 | 33 |

## Test: hand imputation vs didimputation (full sample, unweighted)

- warnings: hand +32.65%, didimputation +32.65% (match)
- complexity: hand +60.38%, didimputation +60.38% (match)
- combined: hand +112.75%, didimputation +112.75% (match)

Group means from the one shared model (locked estimates refit within each group, so they differ a little):

- warnings by window: W1 +37.2%; W2 +58.6%; W3 +11.1%
- complexity by window: W1 +40.5%; W2 +105.8%; W3 +40.5%
- combined by window: W1 +92.9%; W2 +226.3%; W3 +56.1%
- warnings by size: small +14.0%; medium +35.5%; large +51.8%
- complexity by size: small +30.2%; medium +77.4%; large +79.9%
- combined by size: small +48.4%; medium +140.4%; large +173.0%
- warnings by label: not Yes +38.3%; Yes +30.3%
- complexity by label: not Yes +82.6%; Yes +51.6%
- combined by label: not Yes +152.6%; Yes +97.4%

- bootstrap redraws that ran: 499 of 499

## Results: difference from the reference group, holding the other factors fixed
Reference groups: W1, small, not Yes. Lower is better.

### Model A: window + size + label

| term | warnings | complexity | combined |
|---|---|---|---|
| labelYes | -11.3% [-34.6, +20.1] | -22.8% [-45.2, +7.5] | -31.6% [-63.1, +26.7] |
| sizelarge | +28.4% [-16.1, +79.8] | +37.8% [-9.8, +103.4] | +76.9% [-24.1, +265.8] |
| sizemedium | +17.1% [-7.6, +50.4] | +38.9% [+2.2, +96.8] clear | +62.7% [-4.6, +182.7] |
| windowW2 | +9.7% [-23.7, +55.3] | +37.5% [-9.0, +110.8] | +51.0% [-28.3, +216.3] |
| windowW3 | -17.6% [-36.1, +9.3] | +2.8% [-21.2, +40.9] | -15.4% [-49.9, +45.9] |


### Model B: window + size

| term | warnings | complexity | combined |
|---|---|---|---|
| sizelarge | +22.6% [-14.2, +62.6] | +24.7% [-19.6, +74.8] | +52.9% [-30.1, +183.7] |
| sizemedium | +14.3% [-9.4, +44.6] | +31.8% [-2.4, +87.5] | +50.5% [-7.0, +164.0] |
| windowW2 | +11.6% [-21.9, +56.1] | +42.6% [-4.6, +119.3] | +59.1% [-24.2, +240.5] |
| windowW3 | -17.7% [-35.8, +7.2] | +2.7% [-20.7, +41.2] | -15.5% [-48.8, +47.2] |


