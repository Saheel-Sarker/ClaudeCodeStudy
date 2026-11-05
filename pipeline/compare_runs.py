"""Compare estimates and installed packages across replication runs.

Usage: python pipeline/compare_runs.py <baseline_dir> <other_dir> [<other_dir> ...]
Reports, per run: max absolute difference in estimate and std.error over all
(outcome, term) cells of dynamic_estimates.csv and static_estimates.csv, the month-0
lines_added effect in percent, and which installed packages differ from the baseline.
"""
import csv
import math
import os
import sys


def load(d, name):
    with open(os.path.join(d, name), encoding="utf-8") as f:
        return {(r["outcome"], r["term"]): r for r in csv.DictReader(f)}


def packages(d):
    p = os.path.join(d, "packages.tsv")
    if not os.path.exists(p):
        return None
    with open(p, encoding="utf-8") as f:
        next(f)
        return dict(line.rstrip("\n").split("\t") for line in f if line.strip())


def main(base, others):
    for name in ("dynamic_estimates.csv", "static_estimates.csv"):
        b = load(base, name)
        for o in others:
            x = load(o, name)
            keys = sorted(set(b) | set(x))
            missing = [k for k in keys if k not in b or k not in x]
            de = ds = 0.0
            worst = None
            for k in keys:
                if k in missing:
                    continue
                e = abs(float(b[k]["estimate"]) - float(x[k]["estimate"]))
                s = abs(float(b[k]["std.error"]) - float(x[k]["std.error"]))
                if e > de:
                    de, worst = e, k
                ds = max(ds, s)
            print(f"{name:24s} {os.path.basename(o):28s} cells={len(keys)-len(missing)} "
                  f"missing={len(missing)} max|d estimate|={de:.2e} max|d se|={ds:.2e} worst={worst}")
    for d in [base] + list(others):
        r = load(d, "dynamic_estimates.csv").get(("lines_added", "0"))
        if r:
            print(f"lines_added t=0 in {os.path.basename(d):28s} {100*(math.exp(float(r['estimate']))-1):+.2f}%")
    pb = packages(base)
    for o in others:
        po = packages(o)
        if pb is None or po is None:
            print(f"packages: skipped for {os.path.basename(o)} (no packages.tsv in baseline or run)")
            continue
        diff = {p: (pb.get(p), po.get(p)) for p in set(pb) | set(po) if pb.get(p) != po.get(p)}
        print(f"packages differing in {os.path.basename(o)}: {len(diff)} of {len(set(pb)|set(po))}")
        for p, (a, c) in sorted(diff.items()):
            print(f"   {p}: {a} -> {c}")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    main(sys.argv[1], sys.argv[2:])
