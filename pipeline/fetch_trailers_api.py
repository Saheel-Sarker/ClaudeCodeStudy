#!/usr/bin/env python3
"""
Fill in the RQ3 trailer list (prereg/rq3_windows.md s8.2, descriptive only) for adopter files that lack it.

Why: scan_study.save_adopter_files() saves `commits_first_4_months` only when it creates an adopter's file, and skips
files that already exist. Most adopter files were created first by fetch_claude_files_api.py (RQ2), which leaves the
trailer list out, so after the scans only 20 of 432 files had it (found 2026-12-02 after the analysis run; C-019).

What: for each file in data/interim/study_claude_files/ without `commits_first_4_months` but with an `adoption_date`,
list the commits on the default branch from the first day of the adoption month up to the first day of the month 4
months later (the same window as the scanner's `git log --since --until`), and keep each commit's Co-Authored-By lines.
Adds `commits_first_4_months` and `trailers_source: "api"` to the file. Files that already have the list are untouched.
Resumable: GitHub answers are cached in data/raw/count/trailers_api.json.
"""
import glob
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca
from scan_study import CLAUDE_DIR


def window(adate):
    y, m = int(adate[:4]), int(adate[5:7])
    end_y, end_m = (y + (m + 3) // 12, (m + 3) % 12 + 1)   # same arithmetic as scan_study.save_adopter_files
    return f"{adate[:7]}-01T00:00:00Z", f"{end_y:04d}-{end_m:02d}-01T00:00:00Z"


def fetch(full, since, until):
    out, url, params = [], f"{ca.API}/repos/{full}/commits", {"since": since, "until": until, "per_page": 100}
    while url:
        r = ca.get(url, **params)
        time.sleep(ca.SLEEP_CORE)
        if r is None:
            return None
        for c in r.json():
            msg = c["commit"]["message"] or ""
            co = [l.strip() for l in msg.splitlines() if l.lower().startswith("co-authored-by:")]
            out.append({"sha": c["sha"][:10], "date": c["commit"]["committer"]["date"], "co_authored_by": co})
        url, params = r.links.get("next", {}).get("url"), {}
    return out


def main():
    ca.init_session()
    cache = ca.Cache("trailers_api.json")
    files = sorted(glob.glob(os.path.join(CLAUDE_DIR, "*.json")))
    todo, skipped_have, skipped_nodate, failed = [], 0, 0, []
    for p in files:
        d = json.load(open(p, encoding="utf-8"))
        if "commits_first_4_months" in d:
            skipped_have += 1
        elif not d.get("adoption_date"):
            skipped_nodate += 1
        else:
            todo.append((p, d))
    print(f"adopter files: {len(files)}; already have the list: {skipped_have}; no adoption date: {skipped_nodate}; "
          f"to fill: {len(todo)}")
    for i, (p, d) in enumerate(todo, 1):
        since, until = window(d["adoption_date"])
        key = f"{d['repo']}|{since}|{until}"
        commits = cache.get(key)
        if commits is None:
            commits = fetch(d["repo"], since, until)
            if commits is None:
                failed.append(d["repo"])
                continue
            cache.put(key, commits)
        d["commits_first_4_months"] = commits
        d["trailers_source"] = "api"
        with open(p, "w", encoding="utf-8") as f:
            json.dump(d, f)
        if i % 50 == 0:
            print(f"  {i} of {len(todo)}", flush=True)
    cache.save()
    print(f"filled {len(todo) - len(failed)}; GitHub no longer serves {len(failed)}: {', '.join(failed[:10])}")


if __name__ == "__main__":
    main()
