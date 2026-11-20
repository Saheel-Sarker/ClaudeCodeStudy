#!/usr/bin/env python3
"""
Study scans (step S4): scan every study project once a month with SonarQube and record the paper's outcome metrics.

Same method as the pilot (pipeline/s1_pilot_runner.py, which this reuses) and as the authors' scripts/run_sonarqube.py:
check out the last commit on or before each month-end, run sonar-scanner natively, read the metrics from the SonarQube API.
Each project is scanned over its own window (start_month to end_month in data/interim/study_projects.csv, built by
make_study_list.py): 6 months before to 4 months after adoption for adopters. A month whose last commit is the same as the
previous month's is not rescanned; it is recorded as "skipped", and the panel step carries the earlier values forward.

Metrics recorded (the authors' list): ncloc, bugs, vulnerabilities, code_smells, duplicated_lines_density,
comment_lines_density, cognitive_complexity, software_quality_maintainability_remediation_effort. "Static analysis
warnings" is built from these later, in the panel step, not here.

LOCK CHECK: the runner refuses to start unless the rulesets (prereg/ files) are committed and unchanged since their
commit, so that no result can exist before the rules are locked. --test skips the check and writes to separate files.

Resumable (each finished scan is a row in data/interim/study_scans.csv). Clones are deleted after a project is done
(--keep-clones to keep them). Needs the native SonarQube running on 127.0.0.1:9000 and SONAR_TOKEN in .env.
USAGE: python pipeline/scan_study.py --workers 2          (the real run)
       python pipeline/scan_study.py --test --only owner/name --limit 1 --projects <csv>     (a trial; no lock check)
"""
import argparse
import csv
import os
import re
import shutil
import stat
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca
import s1_pilot_runner as pr
import requests

PROJECTS = os.path.join(ca.INTERIM_DIR, "study_projects.csv")
OUT = os.path.join(ca.INTERIM_DIR, "study_scans.csv")
METRICS = ["ncloc", "bugs", "vulnerabilities", "code_smells", "duplicated_lines_density", "comment_lines_density",
           "cognitive_complexity", "software_quality_maintainability_remediation_effort"]
FIELDS = ["repo", "role", "month", "commit", "commit_date", "status", "note", "checkout_s", "scanner_s", "ce_wait_s",
          "ce_exec_s", "total_s", *METRICS, "ncloc_language_distribution", "sonarqube_mem", "finished_at"]
REQUIRED_LOCKED = ["prereg/rq1_comparison.md", "prereg/rq2_config_size.md", "prereg/rq3_windows.md",
                   "prereg/addenda/2026-11-05_review_confirmations.md", "prereg/addenda/2026-11-19_w4_budget.md"]
LOCK = threading.Lock()
STATE = {"test": False, "out": OUT, "prefix": "study_"}


def check_locked():
    bad = []
    for f in REQUIRED_LOCKED:
        tracked = subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=ca.ROOT, capture_output=True).returncode == 0
        dirty = subprocess.run(["git", "status", "--porcelain", "--", f], cwd=ca.ROOT, capture_output=True, text=True).stdout.strip()
        if not tracked:
            bad.append(f"{f}: not committed yet")
        elif dirty:
            bad.append(f"{f}: changed since its last commit")
    return bad


def months(start, end):
    out, cur = [], start
    while cur <= end:
        out.append(cur)
        t = int(cur[:4]) * 12 + int(cur[4:]) + 0
        cur = f"{t // 12:04d}{t % 12 + 1:02d}"
    return out


def append(row):
    row["finished_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with LOCK:
        new = not os.path.exists(STATE["out"])
        os.makedirs(os.path.dirname(STATE["out"]), exist_ok=True)
        with open(STATE["out"], "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            if new:
                w.writeheader()
            w.writerow(row)


def load_done():
    done = set()
    if os.path.exists(STATE["out"]):
        with open(STATE["out"], newline="", encoding="utf-8") as f:
            for r in csv.DictReader(f):
                done.add((r["repo"], r["month"]))
    return done


def scan_snapshot(full, role, path, ym, sha, cdate):
    key = STATE["prefix"] + full.replace("/", "_")
    version = f"{ym[:4]}-{ym[4:]}"
    row = {"repo": full, "role": role, "month": ym, "commit": sha[:10], "commit_date": cdate, "status": "", "note": ""}
    t0 = time.time()
    pr.git(path, "reset", "--hard", "--quiet")
    pr.git(path, "clean", "-fdxq")
    p = pr.git(path, "checkout", "-f", "--quiet", sha)
    row["checkout_s"] = round(time.time() - t0, 1)
    if p.returncode != 0:
        row.update(status="failed", note="checkout: " + p.stderr[-200:])
        return row
    pr.wait_queue_idle()
    flags = [f"-Dsonar.projectKey={key}", f"-Dsonar.projectName={key}", f"-Dsonar.projectVersion={version}",
             "-Dsonar.sources=.", "-Dsonar.java.binaries=.", "-Dsonar.scm.disabled=true"]
    cmd = [pr.SCANNER_BAT, *flags, f"-Dsonar.host.url={pr.SONAR}", f"-Dsonar.nodejs.executable={pr.NODE_EXE}"]
    t1 = time.time()
    try:
        p = pr.run_native(cmd, path, pr.TIME_LIMIT_S, {**os.environ})
    except subprocess.TimeoutExpired:
        row.update(scanner_s=round(time.time() - t1, 1), total_s=round(time.time() - t1, 1), status="timeout",
                   note=f"scanner exceeded {pr.TIME_LIMIT_S // 60} min")
        return row
    row["scanner_s"] = round(time.time() - t1, 1)
    if p.returncode != 0:
        tail = (p.stdout + p.stderr).strip().splitlines()[-4:]
        row.update(total_s=row["scanner_s"], status="failed", note="scanner: " + " | ".join(tail)[-300:])
        return row
    mt = re.search(r"api/ce/task\?id=([0-9a-fA-F-]+)", p.stdout + p.stderr)
    task_id = mt.group(1) if mt else None
    t2 = time.time()
    state, exec_ms, err = "MISSING", None, ""
    while task_id and time.time() - t1 < pr.TIME_LIMIT_S:
        try:
            t = requests.get(pr.SONAR + "/api/ce/task", params={"id": task_id}, auth=pr.auth(), timeout=30).json()["task"]
        except Exception:
            time.sleep(3)
            continue
        state = t["status"]
        if state in ("SUCCESS", "FAILED", "CANCELED"):
            exec_ms, err = t.get("executionTimeMs"), t.get("errorMessage", "")
            break
        time.sleep(2)
    row["ce_wait_s"] = round(time.time() - t2, 1)
    row["ce_exec_s"] = round(exec_ms / 1000, 1) if exec_ms else ""
    row["total_s"] = round(time.time() - t1, 1)
    row["sonarqube_mem"] = pr.sonar_mem()
    if state != "SUCCESS":
        row.update(status="timeout" if state not in ("FAILED", "CANCELED", "MISSING") else "failed",
                   note=f"server task {state}: {err[:200]}")
        return row
    j = requests.get(pr.SONAR + "/api/measures/component",
                     params={"component": key, "metricKeys": ",".join(METRICS + ["ncloc_language_distribution"])},
                     auth=pr.auth(), timeout=30).json()
    meas = {x["metric"]: x["value"] for x in j.get("component", {}).get("measures", [])}
    for m in METRICS:
        row[m] = meas.get(m, "")
    row["ncloc_language_distribution"] = meas.get("ncloc_language_distribution", "")
    row["status"] = "ok"
    return row


def rmtree_force(path):
    def onerror(func, p, exc):
        os.chmod(p, stat.S_IWRITE)
        func(p)
    shutil.rmtree(path, onerror=onerror)


def run_project(p, done, limit, keep_clones):
    full, role = p["full_name"], p["role"]
    r = {"full_name": full, "url": f"https://github.com/{full}.git", "slot": role, "language": ""}
    try:
        path = pr.ensure_clone(r)
    except Exception as e:
        if (full, "clone") not in done:
            append({"repo": full, "role": role, "month": "clone", "status": "failed", "note": str(e)[:250]})
            done.add((full, "clone"))
        print(f"  {full}: could not clone ({str(e)[:80]})", flush=True)
        return
    last_sha, scanned = None, 0
    for ym in months(p["start_month"], p["end_month"]):
        sha, cdate = pr.commit_for(path, int(ym[:4]), int(ym[4:]))
        if sha is None:
            if (full, ym) not in done:
                append({"repo": full, "role": role, "month": ym, "status": "skipped", "note": "no commit yet by this month-end"})
                done.add((full, ym))
            continue
        same = sha == last_sha
        last_sha = sha
        if (full, ym) in done:
            continue
        if same:
            append({"repo": full, "role": role, "month": ym, "commit": sha[:10], "status": "skipped",
                    "note": "same commit as the previous month; not rescanned"})
            done.add((full, ym))
            continue
        if limit and scanned >= limit:
            break
        if shutil.disk_usage("C:\\").free / 1e9 < pr.MIN_FREE_GB:
            sys.exit(f"STOP: under {pr.MIN_FREE_GB} GB free on C:")
        pr.wait_for_memory()
        row = scan_snapshot(full, role, path, ym, sha, cdate)
        append(row)
        done.add((full, ym))
        scanned += 1
        print(f"    {full} {ym}: {row['status']} in {row.get('total_s', '?')}s, ncloc {row.get('ncloc', '')} {row.get('note', '')[:100]}",
              flush=True)
    if not keep_clones and not STATE["test"]:
        try:
            rmtree_force(path)
        except Exception as e:
            print(f"  could not delete clone of {full}: {e}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--projects", default=PROJECTS)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--only", help="owner/name of one project")
    ap.add_argument("--limit", type=int, default=0, help="scan at most this many snapshots per project (trial)")
    ap.add_argument("--keep-clones", action="store_true")
    ap.add_argument("--test", action="store_true", help="skip the lock check; separate output file and project keys")
    a = ap.parse_args()
    ca.load_env()
    if not os.environ.get("SONAR_TOKEN"):
        sys.exit("SONAR_TOKEN missing from .env")
    pr.NATIVE = True
    pr.WORKERS = max(1, a.workers)
    if a.test:
        STATE.update(test=True, out=os.path.join(ca.INTERIM_DIR, "study_scans_TEST.csv"), prefix="test_")
    else:
        bad = check_locked()
        if bad:
            sys.exit("LOCK CHECK FAILED: the rulesets must be committed before any study scan.\n  " + "\n  ".join(bad) +
                     "\nCommit them (and do not edit them afterwards), then rerun.")
    with open(a.projects, newline="", encoding="utf-8") as f:
        projects = [p for p in csv.DictReader(f) if not a.only or p["full_name"] == a.only]
    done = load_done()
    print(f"{len(projects)} projects; {len(done)} snapshots already recorded; {pr.WORKERS} scanner(s)", flush=True)
    t0 = time.time()
    with ThreadPoolExecutor(max_workers=pr.WORKERS) as ex:
        list(ex.map(lambda p: run_project(p, done, a.limit, a.keep_clones), projects))
    print(f"\nfinished in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
