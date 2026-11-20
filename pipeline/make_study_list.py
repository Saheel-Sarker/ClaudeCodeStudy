#!/usr/bin/env python3
"""
Build the list of projects the study will scan (step S3 -> S4), from the adopters and their matched lookalikes.

Scan window per project (decided 2026-11-19, plan A): 6 months before to 4 months after the adoption month, 11 monthly
scans. A lookalike takes the window of the adopter it was matched to. A lookalike shared by several adopters needs the
union of their windows (earliest start to latest end), so it is scanned once.

Inputs : data/interim/count_sample_files.csv  (eligible adopters)   data/interim/matches.csv  (3 lookalikes each)
Output : data/interim/study_projects.csv  with columns: full_name, role, adoption_month, window, start_month, end_month
Counts are printed at every step. Run with the project's Python (needs only the standard library).
"""
import csv
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca

PRE, POST = 6, 4
# Main study only. W4 is never scanned before W1-W3 are done (prereg/addenda/2026-11-19_w4_budget.md); it gets its own
# list later, if the W4 rule allows.
WINDOWS = {"W1", "W2", "W3"}


def ym_add(ym, k):
    t = int(ym[:4]) * 12 + (int(ym[4:]) - 1) + k
    return f"{t // 12:04d}{t % 12 + 1:02d}"


def main():
    adopters = {}
    with open(os.path.join(ca.INTERIM_DIR, "count_sample_files.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("eligible") == "1" and r["full_name"] not in adopters and r.get("window") in WINDOWS:
                adopters[r["full_name"]] = {"adoption_month": r["adopted"][:7].replace("-", ""), "window": r.get("window", "")}
    print(f"eligible adopters in the sample: {len(adopters)}")
    rows, controls = [], {}
    with open(os.path.join(ca.INTERIM_DIR, "matches.csv"), newline="", encoding="utf-8") as f:
        matches = list(csv.DictReader(f))
    print(f"adopters with a match row: {len(matches)}")
    n_slots = 0
    for m in matches:
        a = adopters.get(m["adopter"])
        if not a:
            continue
        s, e = ym_add(a["adoption_month"], -PRE), ym_add(a["adoption_month"], POST)
        rows.append({"full_name": m["adopter"], "role": "adopter", "adoption_month": a["adoption_month"],
                     "window": a["window"], "start_month": s, "end_month": e})
        for i in (1, 2, 3):
            c = m.get(f"control_{i}", "")
            if c:
                n_slots += 1
                lo, hi = controls.get(c, (s, e))
                controls[c] = (min(lo, s), max(hi, e))
    for c, (s, e) in sorted(controls.items()):
        rows.append({"full_name": c, "role": "control", "adoption_month": "", "window": "", "start_month": s, "end_month": e})
    n_ad = sum(r["role"] == "adopter" for r in rows)
    print(f"adopters {n_ad}; lookalike slots {n_slots}; distinct lookalikes {len(controls)} "
          f"(reuse factor {n_slots / max(len(controls), 1):.2f})")
    def n_scans(r):
        a, b = r["start_month"], r["end_month"]
        return (int(b[:4]) * 12 + int(b[4:])) - (int(a[:4]) * 12 + int(a[4:])) + 1
    total = sum(n_scans(r) for r in rows)
    print(f"projects to scan: {len(rows)}; snapshots (upper bound, unchanged months are skipped): {total}; "
          f"about {total * 2.3 / 60:.0f} hours at 2.3 minutes per scan")
    out = os.path.join(ca.INTERIM_DIR, "study_projects.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["full_name", "role", "adoption_month", "window", "start_month", "end_month"])
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
