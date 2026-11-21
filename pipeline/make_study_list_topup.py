#!/usr/bin/env python3
"""
Append the top-up and the extra W3 adopters to the scan list (dated note prereg/addenda/2026-11-20_sample_topup_and_trend.md).

Keeps the main study exactly as scanned so far:
  - data/interim/study_projects_main.csv (the 594 main projects) is kept row for row, in the same order;
  - the main adopters keep their lookalikes from data/interim/matches_main.csv (matching was rerun with all adopters, so
    the new run may pick other lookalikes for them; those are ignored, because the main lookalikes are already scanned).
Adds, after the main rows:
  1. "topup": W1 and W2 adopters from pages 801 and later, with their lookalikes from the new matching run;
  2. "w3extra": W3 adopters from pages 801 and later, in a random order (seed 834), with their lookalikes, scanned last.
  W4 adopters are not added (W4 rule, dated note 3).
A lookalike already in the list keeps its row; if a new adopter needs months outside its scan window, the window is widened.
Writes data/interim/study_projects.csv and data/interim/matches.csv (main matches + new adopters' matches), and prints counts.
"""
import csv
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca
from make_study_list import ym_add, PRE, POST

I = ca.INTERIM_DIR


def read(name):
    with open(os.path.join(I, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def main():
    main_rows = read("study_projects_main.csv")
    main_matches = {m["adopter"]: m for m in read("matches_main.csv")}
    new_matches = {m["adopter"]: m for m in read("matches.csv")}
    main_set = {r["full_name"] for r in read("count_sample_files_800pages.csv") if r.get("eligible") == "1"}
    adopters = {}
    for r in read("count_sample_files.csv"):
        if r.get("eligible") == "1" and r["full_name"] not in adopters:
            adopters[r["full_name"]] = {"adoption_month": r["adopted"][:7].replace("-", ""), "window": r.get("window", "")}
    topup = sorted(a for a, v in adopters.items() if a not in main_set and v["window"] in ("W1", "W2"))
    # W3 extras come only from pages 801-1900 (dated note 8: W3 adopters from the second top-up are not added)
    p1900 = os.path.join(I, "count_sample_files_1900pages.csv")
    w3_pool = {r["full_name"] for r in read("count_sample_files_1900pages.csv") if r.get("eligible") == "1"} if os.path.exists(p1900) else set(adopters)
    w3extra = sorted(a for a, v in adopters.items() if a not in main_set and v["window"] == "W3" and a in w3_pool)
    random.Random(834).shuffle(w3extra)
    print(f"main projects kept: {len(main_rows)}; new adopters: top-up {len(topup)}, W3 extras {len(w3extra)}")

    rows = [dict(r) for r in main_rows]
    index = {r["full_name"]: r for r in rows}
    merged_matches = dict(main_matches)
    unmatched, added_ctrl, widened = 0, 0, 0
    for group, names in (("topup", topup), ("w3extra", w3extra)):
        for a in names:
            m = new_matches.get(a)
            ctrls = [m.get(f"control_{i}", "") for i in (1, 2, 3)] if m else []
            ctrls = [c for c in ctrls if c]
            if not ctrls:
                unmatched += 1
                continue
            merged_matches[a] = m
            info = adopters[a]
            s, e = ym_add(info["adoption_month"], -PRE), ym_add(info["adoption_month"], POST)
            rows.append({"full_name": a, "role": "adopter", "adoption_month": info["adoption_month"], "window": info["window"],
                         "start_month": s, "end_month": e})
            index[a] = rows[-1]
            for c in ctrls:
                if c in index:
                    r = index[c]
                    if s < r["start_month"] or e > r["end_month"]:
                        r["start_month"], r["end_month"] = min(r["start_month"], s), max(r["end_month"], e)
                        widened += 1
                else:
                    rows.append({"full_name": c, "role": "control", "adoption_month": "", "window": "", "start_month": s, "end_month": e})
                    index[c] = rows[-1]
                    added_ctrl += 1
    print(f"added adopters with lookalikes: {sum(1 for r in rows[len(main_rows):] if r['role'] == 'adopter')}; "
          f"without any lookalike (not added): {unmatched}; new lookalikes: {added_ctrl}; existing lookalikes widened: {widened}")
    print(f"projects in the scan list: {len(rows)} (main {len(main_rows)} first, then top-up, then W3 extras)")
    with open(os.path.join(I, "study_projects.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["full_name", "role", "adoption_month", "window", "start_month", "end_month"])
        w.writeheader()
        w.writerows(rows)
    fields = list(next(iter(main_matches.values())).keys())
    with open(os.path.join(I, "matches.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=fields, extrasaction="ignore")
        w.writeheader()
        w.writerows(merged_matches.values())
    print("wrote study_projects.csv and matches.csv")


if __name__ == "__main__":
    main()
