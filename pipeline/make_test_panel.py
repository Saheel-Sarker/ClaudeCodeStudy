#!/usr/bin/env python3
"""
Made-up test data for the analysis code (NOT study data): a panel in the exact format of build_panel.py, a matches file
and an RQ2 sizes file, with effects planted at known values, so pipeline/r/run_analysis.R can be checked: does it recover
what we planted?

Planted effects (log scale): warnings +0.25 overall; complexity +0.30, but 0.15 lower for "longer" instruction files and
0.15 lower for W3 adopters; lines added +1.0 at horizon 0, +0.4 at 1, 0 afterwards. Everything else 0.
Also planted, to exercise the rules: a quarter of the groups use Rust (not read by SonarQube; dated note 11); a few
repositories have months with no scan metrics (dropped by the full-scan rule of dated note 7); an LLM-label file in which
"longer" files are mostly Yes (dated note 10); and a count-pass summary giving the window weights (dated note 7).
Writes to a folder given as the first argument (default: the scratchpad-like folder data/test/).
"""
import csv
import math
import os
import random
import sys

out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(__file__), "..", "data", "test")
os.makedirs(out, exist_ok=True)
rng = random.Random(834)
WIN = [("W1", 202503, 202509, 60), ("W2", 202510, 202601, 60), ("W3", 202602, 202605, 90)]
LANGS = ["TypeScript", "Python", "Go", "Rust"]


def ym_add(ym, k):
    t = (ym // 100) * 12 + (ym % 100 - 1) + k
    return (t // 12) * 100 + t % 12 + 1


def months(a, b):
    out, m = [], a
    while m <= b:
        out.append(m)
        m = ym_add(m, 1)
    return out


adopters, rows, matches, sizes, labels = [], [], [], [], []
INCOMPLETE = {"ad/W1-1", "ad/W2-2", "ad/W3-3"}  # adopters with one unscanned month
cid = 0
for w, a, b, n in WIN:
    span = months(a, b)
    for i in range(n):
        adopters.append((f"ad/{w}-{i}", w, rng.choice(span), rng.choice(LANGS), "main" if i < n * .6 else ("topup" if w != "W3" else "w3extra")))
for name, w, adopt, lang, samp in adopters:
    long_file = rng.random() < .5
    sizes.append({"repo": name, "lines": rng.randint(60, 400) if long_file else rng.randint(5, 59), "pointer_only": 0,
                  "missing_import": 0, "keyword_score": rng.randint(0, 5), "auto_generated": int(rng.random() < .1)})
    labels.append({"repo": name, "rating": ("Yes" if rng.random() < .8 else "Partly") if long_file else ("Yes" if rng.random() < .3 else "No")})
    ctrls = []
    for k in range(3):
        cid += 1
        ctrls.append(f"ctl/{cid}")
    matches.append({"adopter": name, "adoption_month": adopt, "language": lang, "control_1": ctrls[0], "control_2": ctrls[1], "control_3": ctrls[2]})
    start, end = ym_add(adopt, -6), ym_add(adopt, 4)
    for repo, is_ad in [(name, True)] + [(c, False) for c in ctrls]:
        base = {"commits": rng.uniform(1, 4), "lines": rng.uniform(4, 9), "warn": rng.uniform(2, 6), "cc": rng.uniform(3, 7), "dup": rng.uniform(.5, 2)}
        for t, m in enumerate(months(start, end)):
            h = (m // 100 * 12 + m % 100) - (adopt // 100 * 12 + adopt % 100)
            post = is_ad and h >= 0
            trend = .01 * t
            e_lines = (1.0 if h == 0 else .4 if h == 1 else 0) if post else 0
            e_warn = .25 if post else 0
            e_cc = (.30 - (.15 if long_file else 0) - (.15 if w == "W3" else 0)) if post else 0
            noise = lambda s: rng.gauss(0, s)
            unscanned = (repo in INCOMPLETE and t == 8) or (not is_ad and cid % 97 == 0 and repo == ctrls[0] and t == 3)
            rows.append({
                "repo_name": repo, "time": f"{m // 100}-{m % 100:02d}", "event": f"{adopt // 100}-{adopt % 100:02d}" if is_ad else "",
                "role": "adopter" if is_ad else "control", "window": w if is_ad else "", "sample": samp if is_ad else samp,
                "language": lang, "commits": max(0, round(math.exp(base["commits"] + trend + e_lines * .3 + noise(.4)) - 1)),
                "lines_added": max(0, round(math.exp(base["lines"] + trend + e_lines + noise(.5)) - 1)),
                "contributors": rng.randint(1, 5), "stars": rng.randint(0, 20), "issues": rng.randint(0, 10), "age": 300 + 30 * t,
                "ncloc": "" if unscanned else round(math.exp(base["lines"] + 2)), "bugs": 0, "vulnerabilities": 0,
                "code_smells": max(0, round(math.exp(base["warn"] + trend + e_warn + noise(.1)) - 1)),
                "duplicated_lines_density": round(max(0, math.exp(base["dup"] + noise(.1)) - 1), 2),
                "comment_lines_density": 5.0,
                "cognitive_complexity": "" if unscanned else max(0, round(math.exp(base["cc"] + trend + e_cc + noise(.1)) - 1))})

for fname, data in [("panel_monthly.csv", rows), ("matches.csv", matches), ("rq2_sizes.csv", sizes), ("rq2_llm_labels.csv", labels)]:
    with open(os.path.join(out, fname), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0].keys()))
        w.writeheader()
        w.writerows(data)
with open(os.path.join(out, "count_pass_summary.txt"), "w", encoding="utf-8") as f:
    f.write("ELIGIBLE PER WINDOW (made-up test numbers)\n"
            "  W1 (2025-03-01 to 2025-09-28): 64 in sample, estimated 3000 (95% 2000 - 4000)\n"
            "  W2 (2025-09-29 to 2026-02-04): 81 in sample, estimated 4000 (95% 3000 - 5000)\n"
            "  W3 (2026-02-05 to 2026-06-01): 230 in sample, estimated 12000 (95% 10000 - 14000)\n")
print(f"test data: {len(adopters)} adopters, {cid} lookalikes, {len(rows)} panel rows -> {out}")
