#!/usr/bin/env python3
"""
RQ3 trailer check (prereg/rq3_windows.md section 8.2, descriptive only): among commits in the first 4 calendar months
from adoption, how often `Co-Authored-By` trailers name a Claude model, and which models, per window. Never used to move a
cutoff. Reads data/interim/study_claude_files/*.json (saved by scan_study.py) and data/interim/study_projects.csv.
Output: results/analysis/rq3_trailers.csv and a printed table.
"""
import csv
import glob
import json
import os
import re
import sys
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca

VER = r"([0-9]{1,2}(?:[.-][0-9]{1,2})?)(?![0-9])"
MODEL = re.compile(r"claude[\s-]*(?:(opus|sonnet|haiku|fable|mythos)[\s-]*" + VER + r"?|" + VER + r"[\s-]*(opus|sonnet|haiku))", re.I)


def model_name(line):
    m = MODEL.search(line)
    if not m:
        return "Claude (no model named)" if re.search(r"claude|anthropic", line, re.I) else None
    fam = (m.group(1) or m.group(4) or "").title()
    ver = (m.group(2) or m.group(3) or "").replace("-", ".")
    return f"{fam} {ver}".strip()


def main():
    win = {r["full_name"]: r["window"] for r in csv.DictReader(open(os.path.join(ca.INTERIM_DIR, "study_projects.csv"), encoding="utf-8"))
           if r["role"] == "adopter"}
    stats = defaultdict(lambda: {"repos": 0, "with_list": 0, "commits": 0, "with_claude": 0, "models": Counter()})
    for path in glob.glob(os.path.join(ca.INTERIM_DIR, "study_claude_files", "*.json")):
        d = json.load(open(path, encoding="utf-8"))
        w = win.get(d["repo"])
        if not w or d.get("error"):
            continue
        s = stats[w]
        s["repos"] += 1
        if "commits_first_4_months" in d:
            s["with_list"] += 1   # a file without the list must not count as zero commits (C-019)
        for c in d.get("commits_first_4_months", []):
            s["commits"] += 1
            names = {model_name(l) for l in c["co_authored_by"]} - {None}
            if names:
                s["with_claude"] += 1
                s["models"].update(names)
    out_dir = os.path.join(ca.ROOT, "results", "analysis")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "rq3_trailers.csv"), "w", newline="", encoding="utf-8") as f:
        wr = csv.writer(f)
        wr.writerow(["window", "repos", "repos_with_commit_list", "commits_first_4_months", "commits_with_claude_trailer", "share", "models_named"])
        for w in sorted(stats):
            s = stats[w]
            share = s["with_claude"] / s["commits"] if s["commits"] else 0
            top = "; ".join(f"{k} {v}" for k, v in s["models"].most_common(8))
            wr.writerow([w, s["repos"], s["with_list"], s["commits"], s["with_claude"], f"{share:.3f}", top])
            print(f"{w}: {s['repos']} adopters ({s['with_list']} with a commit list), {s['commits']} commits, {s['with_claude']} with a Claude trailer ({share:.1%}); {top}")


if __name__ == "__main__":
    main()
