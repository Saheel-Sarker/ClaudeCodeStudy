# Exploration results (ADDED AFTER SEEING RESULTS; dated note 21)

Sample: 354 adopters, 1032 lookalikes (main RQ1 sample). Group runs unweighted.
Adopters with a commit list: 354 of 354.

## E1. How much Claude wrote (share of commits in months 0-3 with a Claude trailer; light/heavy split at 17%)

| Group | Adopters | Lines added | Warnings per 1,000 lines | Complexity per 1,000 lines |
|---|---|---|---|---|
| none (0%) | 162 | +169.7% [+107.1, +251.2] | -1.5% [-13.3, +11.8] | +12.0% [-1.0, +26.6] |
| light | 96 | +130.9% [+67.7, +218.1] | -5.7% [-17.3, +7.5] | +6.8% [-3.1, +17.6] |
| heavy | 95 | +109.4% [+35.7, +223.2] | -5.9% [-18.3, +8.4] | +22.9% [-1.8, +53.9] |

## E4a. Model named most often in the adopter's trailers (adopters with no named model left out)

| Group | Adopters | Lines added | Warnings per 1,000 lines | Complexity per 1,000 lines |
|---|---|---|---|---|
| 4.5 or earlier | 31 | +125.3% [+27.8, +297.0] | -0.8% [-14.5, +15.2] | +21.1% [-2.0, +49.7] |
| 4.6 or later | 109 | +164.6% [+92.6, +263.6] | -13.2% [-26.1, +2.1] | +20.8% [-0.4, +46.6] |

E4b keeps 170 of 354 adopters (W1 59, W2 42, W3 69).

## E4b. Tighter windows (adoption month at most 2 months before the window's last month)

| Group | Adopters | Lines added | Warnings per 1,000 lines | Complexity per 1,000 lines |
|---|---|---|---|---|
| W1 | 59 | +91.8% [+16.0, +217.2] | +3.0% [-5.7, +12.6] | +1.5% [-7.8, +11.6] |
| W2 | 42 | +163.4% [+22.3, +467.3] | -9.7% [-24.1, +7.4] | +10.9% [-3.0, +26.9] |
| W3 | 69 | +81.8% [+28.5, +157.3] | -15.7% [-29.7, +1.1] | +19.4% [-0.6, +43.5] |

## E4c. RQ2 size groups, per-size outcomes (cuts 78 and 143 lines, as in the main run)

| Group | Adopters | Lines added | Warnings per 1,000 lines | Complexity per 1,000 lines |
|---|---|---|---|---|
| small | 121 | +120.3% [+67.6, +189.6] | -12.4% [-23.2, -0.2] | +3.8% [-5.9, +14.4] |
| medium | 115 | +177.5% [+105.5, +274.8] | -3.7% [-15.3, +9.3] | +25.9% [+4.6, +51.6] |
| large | 118 | +93.1% [+27.3, +193.0] | +1.6% [-13.8, +19.8] | +15.9% [-1.4, +36.3] |

## E4c. RQ3 windows, per-size outcomes

| Group | Adopters | Lines added | Warnings per 1,000 lines | Complexity per 1,000 lines |
|---|---|---|---|---|
| W1 | 89 | +122.1% [+43.7, +243.2] | +6.3% [-3.7, +17.2] | +2.7% [-5.2, +11.2] |
| W2 | 122 | +187.0% [+95.9, +320.4] | -3.7% [-16.4, +10.9] | +26.4% [+5.5, +51.3] |
| W3 | 143 | +119.6% [+71.3, +181.5] | -13.1% [-25.6, +1.6] | +14.9% [-1.3, +33.8] |

## E2. One score per adopter (complexity per 1,000 lines, months 0-3, actual vs predicted)

Scored: 264 adopters; left out with under 1,000 lines of code at month -1 (or no value): 59; no prediction possible: 31.
Median score -2.0%; middle half from -8.3% to +6.6%.
Correlation of score with Claude share (Spearman): 0.10 (263 adopters with a share).

Best 10 (complexity per line fell most):

- SeismicSystems/seismic-reth (W1): -72%, Claude share 3%,  11,642 lines before
- openforecast-org/smooth (W2): -66%, Claude share 0%,   8,385 lines before
- xinpengfei520/iMoney (W3): -63%, Claude share 100%,  13,946 lines before
- aims-umich/pyMAISE (W3): -60%, Claude share 0%,  28,649 lines before
- ferstar/check-requirements-txt (W2): -58%, Claude share 28%,   1,419 lines before
- actonlang/acton (W1): -47%, Claude share 0%,   1,556 lines before
- xiongchenyu6/dotfiles (W1): -46%, Claude share 58%,   4,601 lines before
- kyopark2014/mcp (W2): -46%, Claude share 0%, 160,254 lines before
- cluesurf/tune (W3): -46%, Claude share 0%,   1,481 lines before
- woopstar/hsem (W3): -45%, Claude share 4%,   5,221 lines before

Worst 10 (complexity per line rose most):

- FinAegis/core-banking-prototype-laravel (W1): +166%, Claude share 70%,   5,857 lines before
- Kuschel-code/JellyfinUpscalerPlugin (W3): +196%, Claude share 67%,   9,973 lines before
- AI4Organization/DALL-E-WebUI (W2): +219%, Claude share 0%,   2,099 lines before
- grafbase/grafbase (W1): +229%, Claude share 0%,  19,166 lines before
- tonkotsuboy/kano-portfolio (W2): +273%, Claude share 56%,   2,331 lines before
- makeplane/plane-mcp-server (W3): +284%, Claude share 20%,   2,440 lines before
- Zenobia000/OpenCV-tools-image-process (W2): +342%, Claude share 84%, 383,361 lines before
- mtalcott/google-photos-deduper (W3): +359%, Claude share 0%,   4,095 lines before
- antoniolago/vaultwarden-kubernetes-secrets (W2): +1811%, Claude share 25%,   6,149 lines before
- burdiuz/react-native-codeditor (W3): +21545%, Claude share 0%,   1,009 lines before
