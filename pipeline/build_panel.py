#!/usr/bin/env python3
"""
Build the analysis panel (step S5): one row per study project per month, the same shape as the authors'
data/panel_event_monthly.csv, from four sources:
  data/interim/study_projects.csv     projects, roles, adoption months, windows, scan windows (make_study_list.py)
  data/interim/study_scans.csv        SonarQube metrics per month (scan_study.py)
  data/interim/study_git_monthly.csv  commits, lines added, contributors per month (scan_study.py)
  data/raw/panel/covariates.parquet   stars, issues, first GH Archive event (panel_covariates_bq.py)
Rules:
  - A month recorded as "skipped: same commit as the previous month" takes the previous scanned month's metrics.
  - A month recorded as "no commit yet" is dropped (the repository did not exist yet).
  - A failed or timed-out scan, or a month not scanned yet, leaves the scan metrics empty (counted in the log).
  - A successful scan with a blank lines-of-code or complexity value (nothing SonarQube could count) gets 0 there
    (dated note 17); the duplicated and comment percentages stay blank.
  - Commits, lines added, contributors, stars, issues: a month with no record is 0 (as in the authors' scripts).
  - age = days from the first GH Archive event (since 2024-01) to the end of the month, 0 before it.
  - sample: "main" = adopter from the original 800-page draw (RQ1, RQ2); "topup" = extra W1/W2 adopter; "w3extra" =
    extra W3 adopter (dated note 2026-11-20). A lookalike lists the samples of the adopters it was matched to.
Output: data/interim/panel_monthly.csv, plus a count log at every step (printed and in results/panel_summary.txt).
Run with: C:/scan-data/venv-matching/Scripts/python.exe pipeline/build_panel.py [--allow-incomplete]
"""
import argparse
import calendar
import csv
import json
import os
import sys
from collections import defaultdict
from datetime import date

import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca

I = ca.INTERIM_DIR
METRICS = ["ncloc", "bugs", "vulnerabilities", "code_smells", "duplicated_lines_density", "comment_lines_density",
           "cognitive_complexity"]
LOG = []


def say(msg):
    print(msg)
    LOG.append(msg)


def months(a, b):
    out, y, m = [], int(a[:4]), int(a[4:])
    while f"{y:04d}{m:02d}" <= b:
        out.append(f"{y:04d}{m:02d}")
        y, m = (y + 1, 1) if m == 12 else (y, m + 1)
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--scans", default=os.path.join(I, "study_scans.csv"))
    ap.add_argument("--git", default=os.path.join(I, "study_git_monthly.csv"))
    ap.add_argument("--projects", default=os.path.join(I, "study_projects.csv"))
    ap.add_argument("--covariates", default=os.path.join(ca.ROOT, "data", "raw", "panel", "covariates.parquet"))
    ap.add_argument("--out", default=os.path.join(I, "panel_monthly.csv"))
    ap.add_argument("--summary", default=os.path.join(ca.ROOT, "results", "panel_summary.txt"))
    a = ap.parse_args()

    proj = pd.read_csv(a.projects, dtype=str).fillna("")
    say(f"projects: {len(proj)} ({(proj.role == 'adopter').sum()} adopters, {(proj.role == 'control').sum()} lookalikes)")

    # samples: main = adopters in the original 800-page draw
    main_set = {r["full_name"] for r in csv.DictReader(open(os.path.join(I, "count_sample_files_800pages.csv"), encoding="utf-8"))
                if r.get("eligible") == "1"}
    sample = {}
    for _, p in proj[proj.role == "adopter"].iterrows():
        sample[p.full_name] = "main" if p.full_name in main_set else ("topup" if p.window in ("W1", "W2") else "w3extra")
    ctrl_samples = defaultdict(set)
    matches = pd.read_csv(os.path.join(I, "matches.csv"), dtype=str).fillna("")
    for _, m in matches.iterrows():
        for i in (1, 2, 3):
            c = m.get(f"control_{i}", "")
            if c and m.adopter in sample:
                ctrl_samples[c].add(sample[m.adopter])
    say("adopters by sample: " + ", ".join(f"{k} {v}" for k, v in pd.Series(sample).value_counts().items()))

    # languages
    lang = {r["full_name"]: r["language"] for r in csv.DictReader(open(os.path.join(I, "count_sample_files.csv"), encoding="utf-8"))
            if r.get("eligible") == "1"}
    gh = json.load(open(os.path.join(ca.CACHE_DIR, "match_gh_repos.json"), encoding="utf-8"))
    for k, v in gh.items():
        lang.setdefault(k, v.get("language") or "")

    # scans
    scans = pd.read_csv(a.scans, dtype=str).fillna("")
    scans = scans[scans.month.str.fullmatch(r"\d{6}")]
    # rows from a 2026-11-25 scanner bug (every file left out; see VOID_ROWS in scan_study.py) are not used
    void = scans.finished_at.between("2026-11-25T07:43", "2026-11-25T07:50", inclusive="left")
    say(f"scan rows void (2026-11-25 sparse-checkout bug, rescanned): {int(void.sum())}")
    scans = scans[~void]
    say(f"scan rows: {len(scans)} (" + ", ".join(f"{k} {v}" for k, v in scans.status.value_counts().items()) + ")")
    scan_by = {(r.repo, r.month): r for r in scans.itertuples(index=False)}

    git = pd.read_csv(a.git, dtype=str).fillna("") if os.path.exists(a.git) else pd.DataFrame(columns=["repo", "month"])
    git_repos = set(git.repo)
    git_by = {(r.repo, r.month): r for r in git.itertuples(index=False)}
    cov = pd.read_parquet(a.covariates)
    cov_by = {(r.repo_name, r.ym): r for r in cov.itertuples(index=False)}
    first = cov.groupby("repo_name")["first_event"].min().to_dict()

    rows, n_drop_nocommit, n_missing_scan, no_git, no_cov = [], 0, 0, set(), set()
    n_zero_filled = {"ncloc": 0, "cognitive_complexity": 0}
    left_out_nocov = []
    for _, p in proj.iterrows():
        full = p.full_name
        if full not in git_repos:
            no_git.add(full)
        if full not in first:
            no_cov.add(full)
            if p.role == "adopter":
                # dated note 18: an adopter with no GH Archive covariates is left out (they would otherwise be 0 below)
                left_out_nocov.append(full)
                continue
        last = None
        for ym in months(p.start_month, p.end_month):
            s = scan_by.get((full, ym))
            vals = None
            if s is not None and s.status == "ok":
                vals = {m: s._asdict()[m] for m in METRICS}
                # dated note 17: a scan that worked but found nothing to count leaves these blank; they are 0
                for m in ("ncloc", "cognitive_complexity"):
                    if vals[m] == "":
                        vals[m] = "0"
                        n_zero_filled[m] += 1
                last = vals
            elif s is not None and s.status == "skipped" and "same commit" in s.note:
                vals = last   # None when the month before failed, timed out or is missing (see below)
            elif s is not None and s.status == "skipped":
                n_drop_nocommit += 1
                continue
            if s is None or s.status not in ("ok", "skipped"):
                last = None   # a failed, timed-out or missing month breaks the chain: a later "same commit" month is
                              # not given an older month's numbers (fixed 2026-11-28 after the code review)
            if vals is None:
                n_missing_scan += 1
                vals = {m: "" for m in METRICS}
            g = git_by.get((full, ym))
            c = cov_by.get((full, ym))
            y, mo = int(ym[:4]), int(ym[4:])
            end = date(y, mo, calendar.monthrange(y, mo)[1])
            fe = first.get(full)
            age = max(0, (end - fe.date()).days) if fe is not None and not pd.isna(fe) else 0
            is_ad = p.role == "adopter"
            rows.append({
                "repo_name": full, "time": f"{ym[:4]}-{ym[4:]}",
                "event": f"{p.adoption_month[:4]}-{p.adoption_month[4:]}" if is_ad else "",
                "role": p.role, "window": p.window if is_ad else "",
                "sample": sample.get(full, "") if is_ad else "+".join(sorted(ctrl_samples.get(full, set()))),
                "language": lang.get(full, ""),
                "commits": int(g.commits) if g else 0, "lines_added": int(g.lines_added) if g else 0,
                "contributors": int(g.contributors) if g else 0,
                "stars": int(c.n_stars) if c else 0, "issues": int(c.n_issues) if c else 0, "age": age, **vals})
    df = pd.DataFrame(rows)
    say(f"panel rows: {len(df)}; dropped {n_drop_nocommit} months before the repository's first commit")
    say(f"rows without scan metrics (failed, timed out or not scanned yet): {n_missing_scan}")
    say(f"successful scans with nothing to count, set to 0 (dated note 17): lines of code {n_zero_filled['ncloc']}, "
        f"cognitive complexity {n_zero_filled['cognitive_complexity']}")
    say(f"projects without git stats yet: {len(no_git)}; without GH Archive covariates: {len(no_cov)}"
        + (f" ({', '.join(sorted(no_cov)[:5])})" if no_cov else ""))
    say(f"adopters left out, no GH Archive covariates (dated note 18): {len(left_out_nocov)}"
        + (f" ({', '.join(sorted(left_out_nocov))})" if left_out_nocov else ""))
    complete = df.groupby("repo_name")["ncloc"].apply(lambda s: (s != "").all())
    say(f"projects with every month scanned: {int(complete.sum())} of {df.repo_name.nunique()}")
    os.makedirs(os.path.dirname(a.out), exist_ok=True)
    df.to_csv(a.out, index=False)
    say(f"wrote {a.out}")
    with open(a.summary, "w", encoding="utf-8") as f:
        f.write("PANEL SUMMARY (generated by pipeline/build_panel.py; do not edit by hand)\n" + "\n".join(LOG) + "\n")


if __name__ == "__main__":
    main()
