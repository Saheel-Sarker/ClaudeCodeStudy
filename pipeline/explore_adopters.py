#!/usr/bin/env python3
"""
Exploration (dated note 21, ADDED AFTER SEEING RESULTS): one row per adopter with
  claude_share   share of commits in months 0-3 with a Claude Co-Authored-By trailer (E1)
  n_commits      commits in months 0-3
  top_model      model named most often in those trailers ("" if none named)
  model_era      "4.5 or earlier" / "4.6 or later" / "" (E4a)
Reads data/interim/study_claude_files/*.json; writes data/interim/explore_adopters.csv.
"""
import csv
import glob
import json
import os
import re
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca
from rq3_trailers import model_name


def era(m):
    v = re.search(r"([0-9]+(?:\.[0-9]+)?)$", m)
    if not v:
        return ""
    x = float(v.group(1))
    return "4.5 or earlier" if x <= 4.5 else "4.6 or later"


def main():
    rows, skipped = [], Counter()
    for p in sorted(glob.glob(os.path.join(ca.INTERIM_DIR, "study_claude_files", "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        cs = d.get("commits_first_4_months")
        if cs is None:
            skipped["no commit list"] += 1
            continue
        models, n_claude = Counter(), 0
        for c in cs:
            names = [model_name(l) for l in c.get("co_authored_by", [])]
            names = [n for n in names if n]
            if names:
                n_claude += 1
                for n in names:
                    if n != "Claude (no model named)":
                        models[n] += 1
        top = models.most_common(1)[0][0] if models else ""
        rows.append({"repo": d["repo"], "n_commits": len(cs), "n_claude": n_claude,
                     "claude_share": round(n_claude / len(cs), 4) if cs else "",
                     "top_model": top, "model_era": era(top) if top else ""})
    out = os.path.join(ca.INTERIM_DIR, "explore_adopters.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"adopters written: {len(rows)}; skipped: {dict(skipped)}")
    print("model era:", Counter(r["model_era"] or "none named" for r in rows))
    print("zero Claude share:", sum(1 for r in rows if r["claude_share"] == 0),
          "; no commits:", sum(1 for r in rows if r["n_commits"] == 0))


if __name__ == "__main__":
    main()
