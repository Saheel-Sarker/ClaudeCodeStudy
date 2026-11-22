"""RQ2 hand check: how well do the human and LLM raters agree, and does file size track the ratings?

Inputs (tracked in git, since hand ratings cannot be regenerated):
  data/handcheck/human_round{1,2,3}.json   human ratings, one list per round
  llm_rating/claude_ratings.json           LLM ratings (rubric v1)
  data/interim/rq2_sizes.csv               file sizes and keyword scores (from rq2_sizes.py)

Outputs:
  data/interim/handcheck_per_file.csv      one row per file: each rater's rating, match, LLM reason
  data/interim/handcheck_metrics.csv       every number reported for the hand check

Main comparison: human round 3 (the round done with the rubric on screen) vs the LLM.

Usage:
  python pipeline/handcheck_agreement.py
  python pipeline/handcheck_agreement.py --import-from C:/scan-data/handcheck_ratings   # bundle page downloads first
"""
import argparse
import csv
import glob
import json
import math
import os
import random
import statistics

from scipy.stats import spearmanr

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HC = os.path.join(ROOT, "data", "handcheck")
OUT = os.path.join(ROOT, "data", "interim")
LEVEL = {"no": 0, "partly": 1, "yes": 2}
ROUND_DIRS = {1: "ratings", 2: "ratings_r2", 3: "ratings_r3"}
SEED, N_BOOT = 834, 2000


def import_rounds(src):
    """Bundle the per-file JSON documents downloaded from the hand-check page into one file per round."""
    os.makedirs(HC, exist_ok=True)
    for rnd, sub in ROUND_DIRS.items():
        rows = []
        for f in sorted(glob.glob(os.path.join(src, sub, "*.json"))):
            with open(f, encoding="utf-8") as fh:
                j = json.load(fh)
            rows.append(j.get("data", j))
        with open(os.path.join(HC, f"human_round{rnd}.json"), "w", encoding="utf-8") as fh:
            json.dump(rows, fh, indent=1, ensure_ascii=False)
        print(f"imported round {rnd}: {len(rows)} files")


def load_human(rnd):
    with open(os.path.join(HC, f"human_round{rnd}.json"), encoding="utf-8") as fh:
        return {r["id"]: r for r in json.load(fh)}


def load_llm():
    with open(os.path.join(ROOT, "llm_rating", "claude_ratings.json"), encoding="utf-8") as fh:
        return {r["id"]: r for r in json.load(fh)}


def kappa(a, b, ids, weighted=False, binary=False):
    """Cohen's kappa. weighted: a Partly-vs-Yes miss counts half. binary: Yes vs not-Yes."""
    f = (lambda x: int(x == "yes")) if binary else (lambda x: LEVEL[x])
    cats = [0, 1] if binary else [0, 1, 2]
    span = cats[-1]
    n = len(ids)
    obs = exp = 0.0
    for x in cats:
        pa = sum(f(a[i]) == x for i in ids) / n
        for y in cats:
            pb = sum(f(b[i]) == y for i in ids) / n
            w = abs(x - y) / span if weighted else float(x != y)
            obs += w * sum(f(a[i]) == x and f(b[i]) == y for i in ids) / n
            exp += w * pa * pb
    return 1 - obs / exp if exp else float("nan")


def kappa_range(a, b, ids, **kw):
    """95% range for kappa: re-draw the 50 files with replacement many times."""
    rng = random.Random(SEED)
    vals = []
    for _ in range(N_BOOT):
        sample = [rng.choice(ids) for _ in ids]
        k = kappa(a, b, sample, **kw)
        if k == k:  # skip draws where kappa is undefined
            vals.append(k)
    vals.sort()
    return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def specific_agreement(a, b, ids, yes):
    """Of the files where either rater gave this side, the share where both did."""
    side = (lambda x: x == "yes") if yes else (lambda x: x != "yes")
    both = sum(side(a[i]) and side(b[i]) for i in ids)
    total = sum(side(a[i]) for i in ids) + sum(side(b[i]) for i in ids)
    return 2 * both / total


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--import-from", help="folder holding ratings/, ratings_r2/, ratings_r3/ page downloads")
    args = ap.parse_args()
    if args.import_from:
        import_rounds(args.import_from)

    human = {r: load_human(r) for r in (1, 2, 3)}
    llm = load_llm()
    ids = sorted(human[3])
    for name, d in [("round 1", human[1]), ("round 2", human[2]), ("LLM", llm)]:
        missing = set(ids) - set(d)
        if missing:
            raise SystemExit(f"{name} is missing files: {sorted(missing)}")
    print(f"files: {len(ids)}")

    rate = {f"round{r}": {i: human[r][i]["rating"].strip().lower() for i in ids} for r in (1, 2, 3)}
    rate["llm"] = {i: llm[i]["rating"].strip().lower() for i in ids}

    with open(os.path.join(OUT, "rq2_sizes.csv"), encoding="utf-8") as fh:
        sizes = {r["repo"]: r for r in csv.DictReader(fh)}
    repo = {i: human[3][i]["repo"] for i in ids}
    no_size = [i for i in ids if repo[i] not in sizes]
    if no_size:
        raise SystemExit(f"no size row for: {no_size}")
    lines = {i: int(sizes[repo[i]]["lines"]) for i in ids}
    keyword = {i: int(sizes[repo[i]]["keyword_score"]) for i in ids}
    median_lines = statistics.median(lines.values())

    metrics = []

    def put(group, metric, value, note=""):
        metrics.append({"group": group, "metric": metric, "value": round(value, 3) if isinstance(value, float) else value, "note": note})

    # 1. how often each rater used each rating
    for r, d in rate.items():
        for lvl in ("yes", "partly", "no"):
            put("counts", f"{r} {lvl}", sum(d[i] == lvl for i in ids))

    # 2. agreement between raters
    pairs = [("round3", "llm", "main"), ("round2", "llm", ""), ("round1", "llm", ""),
             ("round3", "round2", "same person, two rounds"), ("round2", "round1", "same person, two rounds")]
    for x, y, note in pairs:
        a, b, g = rate[x], rate[y], f"{x} vs {y}"
        put(g, "raw agreement", sum(a[i] == b[i] for i in ids) / len(ids), note)
        put(g, "raw agreement, Yes vs not-Yes", sum((a[i] == "yes") == (b[i] == "yes") for i in ids) / len(ids))
        put(g, "kappa", kappa(a, b, ids))
        put(g, "kappa, Yes vs not-Yes", kappa(a, b, ids, binary=True))
        put(g, "weighted kappa", kappa(a, b, ids, weighted=True), "Partly-vs-Yes miss counts half")
        if note == "main":
            lo, hi = kappa_range(a, b, ids)
            put(g, "kappa 95% range", f"{lo:.2f} to {hi:.2f}", f"{N_BOOT} re-draws, seed {SEED}")
            lo, hi = kappa_range(a, b, ids, binary=True)
            put(g, "kappa, Yes vs not-Yes, 95% range", f"{lo:.2f} to {hi:.2f}")
            put(g, "agreement on Yes files", specific_agreement(a, b, ids, yes=True))
            put(g, "agreement on not-Yes files", specific_agreement(a, b, ids, yes=False))
            po = sum((a[i] == "yes") == (b[i] == "yes") for i in ids) / len(ids)
            put(g, "kappa adjusted for lopsided split (PABAK), Yes vs not-Yes", 2 * po - 1)
            for lx in ("no", "partly", "yes"):
                for ly in ("no", "partly", "yes"):
                    put(g, f"table: {x} {lx}, {y} {ly}", sum(a[i] == lx and b[i] == ly for i in ids))

    # 3. does size (and keyword score) track the ratings?
    for r in ("round3", "llm"):
        y3 = [LEVEL[rate[r][i]] for i in ids]
        yb = [int(rate[r][i] == "yes") for i in ids]
        put(f"size vs {r}", "Spearman, size", spearmanr([lines[i] for i in ids], y3)[0])
        put(f"size vs {r}", "Spearman, keyword score", spearmanr([keyword[i] for i in ids], y3)[0])
        put(f"size vs {r}", "Spearman, size, Yes vs not-Yes", spearmanr([lines[i] for i in ids], yb)[0])
        put(f"size vs {r}", "Spearman, keyword score, Yes vs not-Yes", spearmanr([keyword[i] for i in ids], yb)[0])
        big = [i for i in ids if lines[i] > median_lines]
        small = [i for i in ids if lines[i] <= median_lines]
        put(f"size vs {r}", "Yes rate, files above median size", sum(rate[r][i] == "yes" for i in big) / len(big), f"{len(big)} files")
        put(f"size vs {r}", "Yes rate, files at or below median size", sum(rate[r][i] == "yes" for i in small) / len(small), f"{len(small)} files")
        # thirds, as in the RQ2 main test (dated note 10); a file on a cut goes to the lower group
        by_size = sorted(ids, key=lambda i: lines[i])
        # same cut as run_analysis.R: R's quantile(type = 1), the smallest size with at least 1/3 (2/3) of files at or below it
        c1, c2 = lines[by_size[math.ceil(len(ids) / 3) - 1]], lines[by_size[math.ceil(2 * len(ids) / 3) - 1]]
        thirds = {"small": [i for i in ids if lines[i] <= c1],
                  "medium": [i for i in ids if c1 < lines[i] <= c2],
                  "large": [i for i in ids if lines[i] > c2]}
        for g, members in thirds.items():
            put(f"size vs {r}", f"Yes rate, {g} third", sum(rate[r][i] == "yes" for i in members) / len(members),
                f"{len(members)} files")
    put("size", "median lines", median_lines)
    put("size", "thirds cuts (lines)", f"{c1} and {c2}")

    with open(os.path.join(OUT, "handcheck_metrics.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["group", "metric", "value", "note"])
        w.writeheader()
        w.writerows(metrics)

    with open(os.path.join(OUT, "handcheck_per_file.csv"), "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["id", "repo", "lines", "keyword_score", "round1", "round2", "round3", "llm",
                    "match_round3_llm", "llm_reason", "round3_note"])
        for i in ids:
            w.writerow([i, repo[i], lines[i], keyword[i], rate["round1"][i], rate["round2"][i], rate["round3"][i],
                        rate["llm"][i], int(rate["round3"][i] == rate["llm"][i]), llm[i].get("reason", ""),
                        human[3][i].get("note", "")])

    for m in metrics:
        if not m["metric"].startswith("table:"):
            print(f"{m['group']:22} {m['metric']:58} {m['value']}  {m['note']}")
    print(f"wrote {len(metrics)} metrics and {len(ids)} per-file rows to {OUT}")


if __name__ == "__main__":
    main()
