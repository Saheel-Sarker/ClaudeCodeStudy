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
import json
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
SAMPLED = {}   # adopter -> path of its sampled CLAUDE.md (from the count pass)
DEFER_FILE = os.path.join(ca.INTERIM_DIR, "study_deferred.txt")
DEFERRED_LIMIT_S = 90 * 60     # time limit per scan when deferred projects are scanned at the end


def load_deferred():
    if not os.path.exists(DEFER_FILE):
        return set()
    with open(DEFER_FILE, encoding="utf-8") as f:
        return {l.strip() for l in f if l.strip()}


def defer(full):
    """A project whose scan timed out is set aside and scanned at the end with a longer limit (scheduling, not
    exclusion: added 2026-11-20 after umbraco/Umbraco-CMS blocked the server queue for 30 minutes)."""
    with LOCK:
        if full not in load_deferred():
            with open(DEFER_FILE, "a", encoding="utf-8") as f:
                f.write(full + "\n")


def check_locked():
    bad = []
    for f in REQUIRED_LOCKED:
        tracked = subprocess.run(["git", "ls-files", "--error-unmatch", f], cwd=ca.ROOT, capture_output=True).returncode == 0
        dirty = subprocess.run(["git", "status", "--porcelain", "--", f], cwd=ca.ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.strip()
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
        if not new and not STATE.get("tail_checked"):
            # a kill during a write can leave the last line without its newline; close it so the next row is not glued
            # onto it (added 2026-11-28 after the code review). The cut line stays, logged, and fails the field check.
            with open(STATE["out"], "rb") as f:
                f.seek(-1, os.SEEK_END)
                cut = f.read(1) != b"\n"
            if cut:
                with open(STATE["out"], "a", newline="", encoding="utf-8") as f:
                    f.write("\r\n")
                print("  note: the last row of the scan file was cut off by a kill; closed it with a newline", flush=True)
            STATE["tail_checked"] = True
        with open(STATE["out"], "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            if new:
                w.writeheader()
            w.writerow(row)
            f.flush()
            os.fsync(f.fileno())


def _timed_out(repo, month):
    if not os.path.exists(STATE["out"]):
        return False
    with open(STATE["out"], newline="", encoding="utf-8") as f:
        # only the month's LATEST row counts: a month that timed out once but was later scanned is not redone at every
        # start of the deferred pass (fixed 2026-11-28; before, each restart rescanned the first month of every giant)
        last, long_timeouts = {}, 0
        for r in csv.DictReader(f):
            if r["repo"] == repo and r["month"] == month and not is_void(r):
                last = r
                long_timeouts += r["status"] == "timeout" and float(r["total_s"] or 0) >= 0.95 * DEFERRED_LIMIT_S
        # dated note 16: a month that timed out twice at the deferred (90-minute) limit is final, like a month that
        # failed twice; it is not tried again at every restart
        return last.get("status") == "timeout" and long_timeouts < 2


CHECKOUT_FIX_AT = "2026-11-28T08:00"   # UTC; when the checkout fix last changed (latest: Git LFS files left as pointers)
# UTC; rows finished in this window are void: an unescaped "!* " rule (git drops trailing spaces) left out every file of
# a sparse checkout, so months scanned "ok" with no code. They are rescanned; build_panel.py ignores them too.
VOID_ROWS = ("2026-11-25T07:43", "2026-11-25T07:50")


def is_void(r):
    return VOID_ROWS[0] <= r.get("finished_at", "") < VOID_ROWS[1]


def final_missing(repo, done):
    """A month of this project whose latest row is failed or timed out and that will not be tried again (it is in done),
    or "" if none. Timeouts only count in the deferred pass: in the normal pass a timeout defers the project."""
    if not os.path.exists(STATE["out"]):
        return ""
    last = {}
    with open(STATE["out"], newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["repo"] == repo and r["month"] != "clone" and not is_void(r):
                last[r["month"]] = r["status"]
    for m, st in sorted(last.items()):
        if (repo, m) in done and (st == "failed" or (st == "timeout" and STATE.get("deferred_pass"))):
            return m
    return ""


def _fail_count(repo, month):
    """Failures of this month that count toward the two-tries rule (same counting as load_done)."""
    n = 0
    with open(STATE["out"], newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r["repo"] == repo and r["month"] == month and r["status"] == "failed" and not is_void(r):
                stale = r["note"].startswith("checkout:") and r.get("finished_at", "") < CHECKOUT_FIX_AT
                n += not stale
    return n


def load_done():
    done = set()
    if os.path.exists(STATE["out"]):
        with open(STATE["out"], newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        failed = {}
        for r in rows:
            if is_void(r):
                continue
            # checkout failures recorded before the 2026-11-23 file-name fix do not count: those months get a fresh try
            stale = r["status"] == "failed" and r["note"].startswith("checkout:") and r.get("finished_at", "") < CHECKOUT_FIX_AT
            failed[(r["repo"], r["month"])] = failed.get((r["repo"], r["month"]), 0) + (r["status"] == "failed" and not stale)
            if r["status"] != "failed":
                done.add((r["repo"], r["month"]))
        # a failed month is retried once on the next start; after a second failure it is left as failed
        for k, n in failed.items():
            if n >= 2:
                done.add(k)
    return done


def scan_snapshot(full, role, path, ym, sha, cdate):
    key = STATE["prefix"] + full.replace("/", "_")
    version = f"{ym[:4]}-{ym[4:]}"
    row = {"repo": full, "role": role, "month": ym, "commit": sha[:10], "commit_date": cdate, "status": "", "note": ""}
    t0 = time.time()
    lock = os.path.join(path, ".git", "index.lock")
    if os.path.exists(lock):
        # left by a kill during an earlier checkout; with it every git command in this clone fails (2026-11-28 review)
        os.remove(lock)
    pr.git(path, "reset", "--hard", "--quiet")
    pr.git(path, "clean", "-fdxq")
    p = pr.git(path, "checkout", "-f", "--quiet", sha)
    if p.returncode != 0 and ("invalid path" in p.stderr or "unable to create file" in p.stderr):
        # an older commit has a file name Windows does not allow: leave such files out and retry (2026-11-21)
        if clone_skipping_bad_names(path):
            p = pr.git(path, "checkout", "-f", "--quiet", sha)
            row["note"] = "checked out without files whose names Windows does not allow"
    if p.returncode != 0 and "external filter" in p.stderr and "lfs" in p.stderr:
        # the commit stores some files in Git LFS and git-lfs is not installed: check out the small LFS pointer files
        # instead of the large binaries (models, images). LFS is not used for source code, so no metric changes
        # (added 2026-11-28 after PostHog/posthog-foss failed this way)
        for k, v in (("filter.lfs.process", ""), ("filter.lfs.smudge", ""), ("filter.lfs.required", "false")):
            pr.git(path, "config", k, v)
        p = pr.git(path, "checkout", "-f", "--quiet", sha)
        row["note"] = "checked out with Git LFS files left as pointers"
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
        return _scan_and_read(row, cmd, path, key, t1)
    except subprocess.TimeoutExpired:
        # also covers the retry runs below (before 2026-11-28 a timeout there crashed the whole runner)
        row.update(scanner_s=round(time.time() - t1, 1), total_s=round(time.time() - t1, 1), status="timeout",
                   note=(row["note"] + "; " if row["note"] else "") + f"scanner exceeded {pr.TIME_LIMIT_S // 60} min")
        return row


def _scan_and_read(row, cmd, path, key, t1):
    p = pr.run_native(cmd, path, pr.TIME_LIMIT_S, {**os.environ})
    row["scanner_s"] = round(time.time() - t1, 1)
    if p.returncode != 0 and "can't be indexed twice" in (p.stdout + p.stderr):
        # The repository's own sonar-project.properties declares test folders, which overlap with our sonar.sources=.
        # (the authors' setting). Clear the project's test setting so everything is treated as code, as for every other
        # project (added 2026-11-20 after imboy-pub/imboy-flutter failed this way).
        p = pr.run_native(cmd + ["-Dsonar.tests=", "-Dsonar.test.inclusions="], path, pr.TIME_LIMIT_S, {**os.environ})
        row["scanner_s"] = round(time.time() - t1, 1)
        row["note"] = "retried with the project's own test setting cleared"
    if p.returncode != 0 and "InvalidPathException" in (p.stdout + p.stderr):
        # The project's own sonar-project.properties gives test or coverage report paths as wildcards ("**/junit.xml"),
        # which crash the scanner on Windows. Those reports come from the project's CI and never exist in our checkouts,
        # so clearing them changes no metric (added 2026-11-26 after submariner-io/cloud-prepare failed this way).
        p = pr.run_native(cmd + ["-Dsonar.go.tests.reportPaths=", "-Dsonar.go.coverage.reportPaths="], path,
                          pr.TIME_LIMIT_S, {**os.environ})
        row["scanner_s"] = round(time.time() - t1, 1)
        row["note"] = "retried with the project's own report paths cleared"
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


GIT_OUT = os.path.join(ca.INTERIM_DIR, "study_git_monthly.csv")


def git_monthly(path, full):
    """Monthly commits, lines added and contributors (distinct "name <email>" authors, as the authors count them) over the whole default-branch history, as the authors' scripts/analyze_repos.py
    counts them: every commit reachable from the branch tip (merges included), bucketed by COMMIT date; lines added =
    `git diff --numstat` against the first parent; a root commit counts as a commit but adds no lines. Months use UTC
    (the authors used the machine's local time; a commit near midnight on a month boundary can differ)."""
    p = subprocess.run(["git", "-C", path, "-c", "log.showRoot=false", "log", "origin/HEAD", "--diff-merges=first-parent",
                        "--numstat", "--format=@%H %ct %an <%ae>"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        raise RuntimeError("git log failed: " + p.stderr[-200:])
    stats, month = {}, None
    for line in p.stdout.splitlines():
        if line.startswith("@"):
            parts = line.split(" ", 2)
            month = datetime.fromtimestamp(int(parts[1]), timezone.utc).strftime("%Y%m")
            s = stats.setdefault(month, [0, 0, set()])
            s[0] += 1
            s[2].add(parts[2] if len(parts) > 2 else "")
        elif line.strip() and month:
            parts = line.split("\t")
            if len(parts) >= 3 and parts[0] != "-":
                try:
                    stats[month][1] += int(parts[0])
                except ValueError:
                    pass
    return stats


_GIT_REPOS = None


def has_git_stats(full):
    global _GIT_REPOS
    if _GIT_REPOS is None:
        _GIT_REPOS = set()
        if os.path.exists(GIT_OUT):
            with open(GIT_OUT, newline="", encoding="utf-8") as f:
                _GIT_REPOS = {r["repo"] for r in csv.DictReader(f)}
    return full in _GIT_REPOS


def save_git_monthly(path, full):
    with LOCK:
        if os.path.exists(GIT_OUT):
            with open(GIT_OUT, newline="", encoding="utf-8") as f:
                if any(r["repo"] == full for r in csv.DictReader(f)):
                    return
    stats = git_monthly(path, full)
    with LOCK:
        new = not os.path.exists(GIT_OUT)
        with open(GIT_OUT, "a", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            if new:
                w.writerow(["repo", "month", "commits", "lines_added", "contributors"])
            for m in sorted(stats):
                w.writerow([full, m, stats[m][0], stats[m][1], len(stats[m][2])])
            if not stats:
                w.writerow([full, "", 0, 0, 0])


CLAUDE_DIR = os.path.join(ca.INTERIM_DIR, "study_claude_files")
IMPORT_RE = re.compile(r"(?<![\w`/])@([A-Za-z0-9_./~-]+[A-Za-z0-9_/-])")


def git_text(path, sha, fpath):
    p = subprocess.run(["git", "-C", path, "show", f"{sha}:{fpath}"], capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.stdout if p.returncode == 0 else None


def save_adopter_files(path, full, sampled_path):
    """For RQ2 and RQ3 (rulesets prereg/rq2_config_size.md s4 and prereg/rq3_windows.md s8.2), saved before the clone is
    deleted: the adoption commit (first commit touching the sampled CLAUDE.md), the text of the repository's SHALLOWEST
    CLAUDE.md at that commit, the files it imports with @ (one level deep), and the Co-Authored-By trailers of commits in
    the first 4 calendar months from adoption. Raw material only; sizes, groups and counts are computed later."""
    out = os.path.join(CLAUDE_DIR, full.replace("/", "__") + ".json")
    if os.path.exists(out):
        return
    log = subprocess.run(["git", "-C", path, "log", "origin/HEAD", "--format=%H %aI", "--", sampled_path],
                         capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.split("\n")
    log = [l for l in log if l.strip()]
    rec = {"repo": full, "sampled_path": sampled_path}
    if log:
        sha, adate = log[-1].split(" ", 1)                    # oldest commit touching the file
        tree = subprocess.run(["git", "-C", path, "ls-tree", "-r", "--name-only", sha], capture_output=True, text=True, encoding="utf-8", errors="replace").stdout.split("\n")
        cands = sorted([t for t in tree if t.split("/")[-1] == "CLAUDE.md"], key=lambda t: (t.count("/"), t))
        main = cands[0] if cands else sampled_path
        text = git_text(path, sha, main) or ""
        base = os.path.dirname(main)
        imports = []
        for ref in dict.fromkeys(IMPORT_RE.findall(text)):
            rel = ref[2:] if ref.startswith("~/") else ref
            target = os.path.normpath(os.path.join(base, rel)).replace("\\", "/") if not ref.startswith("~") else None
            t = git_text(path, sha, target) if target and not target.startswith("..") else None
            imports.append({"ref": ref, "path": target, "exists": t is not None, "text": t})
        y, m = int(adate[:4]), int(adate[5:7])
        end_y, end_m = (y + (m + 3) // 12, (m + 3) % 12 + 1)
        body = subprocess.run(["git", "-C", path, "log", "origin/HEAD", f"--since={adate[:7]}-01T00:00:00Z",
                               f"--until={end_y:04d}-{end_m:02d}-01T00:00:00Z", "--format=%H%x1f%cI%x1f%B%x1e"],
                              capture_output=True, text=True, encoding="utf-8", errors="replace").stdout
        trailers = []
        for c in body.split("\x1e"):
            parts = c.strip("\n").split("\x1f")
            if len(parts) == 3:
                co = [l.strip() for l in parts[2].splitlines() if l.lower().startswith("co-authored-by:")]
                trailers.append({"sha": parts[0][:10], "date": parts[1], "co_authored_by": co})
        rec.update({"adoption_commit": sha, "adoption_date": adate, "claude_md_paths": cands, "main_path": main,
                    "text": text, "imports": imports, "commits_first_4_months": trailers})
    else:
        rec["error"] = "sampled CLAUDE.md not found on the default branch"
    os.makedirs(CLAUDE_DIR, exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(rec, f)


# "!*[\x01-\x1f]*" leaves out names with control characters (theilgaz/mahfuz has "local.db" + carriage return; 2026-11-23)
WIN_BAD_NAMES = ["/*", "!*:*", '!*"*', "!*<*", "!*>*", "!*|*", "!*\\?*", "!*\\**", "!*./", "!*.", "!* /", "!*\\ ","!*[\x01-\x1f]*"]
# also names ending in a dot or space; "?" and "*" are escaped because unescaped they are wildcards in these patterns,
# and the trailing space is escaped because git drops an unescaped one (then "!*" would leave out every file)


def clone_skipping_bad_names(path):
    """git clone fails on Windows when the repository has file names Windows does not allow (for example ':'). The
    clone's history is complete, only the checkout failed; a sparse checkout leaves out just those files (added
    2026-11-20 after 100mslive/100ms-docs failed). Returns True if the working tree is usable."""
    if not os.path.isdir(os.path.join(path, ".git")):
        return False
    pr.git(path, "config", "core.sparseCheckout", "true")
    pr.git(path, "config", "core.protectNTFS", "false")   # let git read the tree; the sparse rules keep bad names off disk
    pr.git(path, "config", "core.longpaths", "true")
    with open(os.path.join(path, ".git", "info", "sparse-checkout"), "w", encoding="utf-8") as f:
        f.write("\n".join(WIN_BAD_NAMES) + "\n")
    return pr.git(path, "checkout", "-f", "--quiet", "origin/HEAD").returncode == 0


def rmtree_force(path):
    pr.rm_tree(path)   # handles paths over 260 characters (2026-11-30)


def run_project(p, done, limit, keep_clones):
    full, role = p["full_name"], p["role"]
    if STATE.get("extras_deadline") and datetime.now() >= STATE["extras_deadline"]:
        return   # past the W3 extras cutoff (dated note 6)
    if not STATE.get("deferred_pass") and full in load_deferred():
        print(f"  {full}: deferred to the end (an earlier scan timed out)", flush=True)
        return
    r = {"full_name": full, "url": f"https://github.com/{full}.git", "slot": role, "language": ""}
    # finished already (every month recorded, git stats and, for adopters, the CLAUDE.md files saved): skip without
    # cloning, so a restart does not re-download every finished project (added 2026-11-20)
    if all((full, ym) in done for ym in months(p["start_month"], p["end_month"])) and has_git_stats(full) and \
            (role != "adopter" or not SAMPLED.get(full) or
             os.path.exists(os.path.join(CLAUDE_DIR, full.replace("/", "__") + ".json"))):
        return
    clone_error = None
    try:
        path = pr.ensure_clone(r)
    except Exception as e:
        path = os.path.join(pr.CLONES, full.replace("/", "__"))
        if "unable to checkout" in str(e) and clone_skipping_bad_names(path):
            print(f"  {full}: cloned without files whose names Windows does not allow", flush=True)
        else:
            clone_error = e
    if clone_error is not None:
        e = clone_error
        if (full, "clone") not in done:
            append({"repo": full, "role": role, "month": "clone", "status": "failed", "note": str(e)[:250]})
            done.add((full, "clone"))
        print(f"  {full}: could not clone ({str(e)[:80]})", flush=True)
        return
    try:
        save_git_monthly(path, full)
    except Exception as e:
        print(f"  {full}: git stats failed ({str(e)[:80]})", flush=True)
    if role == "adopter" and SAMPLED.get(full):
        try:
            save_adopter_files(path, full, SAMPLED[full])
        except Exception as e:
            print(f"  {full}: adopter files failed ({str(e)[:80]})", flush=True)
    last_sha, scanned = None, 0
    lost = final_missing(full, done)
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
        if lost:
            # the project already has a month that can never be scanned, so the full-scan rule leaves it out: do not
            # spend scan time on its other months (decided by the author 2026-11-28). Status "not_scanned" counts as
            # missing in build_panel.py, never as "no commit yet".
            append({"repo": full, "role": role, "month": ym, "commit": sha[:10], "status": "not_scanned",
                    "note": f"project already incomplete (month {lost} cannot be scanned); not scanned to save time"})
            done.add((full, ym))
            continue
        if limit and scanned >= limit:
            break
        if shutil.disk_usage("C:\\" if pr.IS_WIN else "/").free / 1e9 < pr.MIN_FREE_GB:
            sys.exit(f"STOP: under {pr.MIN_FREE_GB} GB free on the scan disk")
        tries = 0
        while True:
            pr.wait_for_memory()
            try:
                row = scan_snapshot(full, role, path, ym, sha, cdate)
            except Exception as e:
                # e.g. the SonarQube API not answering: record the month as failed (retried once) instead of crashing
                row = {"repo": full, "role": role, "month": ym, "commit": sha[:10], "commit_date": cdate,
                       "status": "failed", "note": f"error: {type(e).__name__}: {str(e)[:200]}"}
            append(row)
            tries += 1
            print(f"    {full} {ym}: {row['status']} in {row.get('total_s', '?')}s, ncloc {row.get('ncloc', '')} {row.get('note', '')[:100]}",
                  flush=True)
            # deferred pass: a month that timed out at 90 min for the first time is tried again right away, so that
            # dated note 16 settles it now instead of after every other month of the project (2026-11-29). Only the
            # order of tries changes; the rule (final after two 90-minute timeouts) is the same.
            if (row["status"] == "timeout" and STATE.get("deferred_pass") and tries == 1 and _timed_out(full, ym)):
                print(f"  {full} {ym}: first 90-minute timeout; trying this month again now", flush=True)
                continue
            # same for a failure in the deferred pass (e.g. "Java heap space" on the largest projects): its one retry
            # is now instead of at the next start (2026-11-29). The rule (final after two failures) is unchanged.
            if row["status"] == "failed" and STATE.get("deferred_pass") and tries == 1 and _fail_count(full, ym) < 2:
                print(f"  {full} {ym}: first failure; trying this month again now", flush=True)
                continue
            break
        if STATE.get("deferred_pass") and ((row["status"] == "timeout" and not _timed_out(full, ym))
                                           or (row["status"] == "failed" and _fail_count(full, ym) >= 2)):
            lost = ym   # final (dated note 16, or failed twice): the project's other months are not scanned (C-010)
        if row["status"] != "ok":
            last_sha = None   # the next month is scanned, never copied from a month that has no numbers (2026-11-28)
        done.add((full, ym))
        scanned += 1
        if row["status"] == "timeout" and not STATE.get("deferred_pass"):
            defer(full)
            print(f"  {full}: deferred to the end after a timeout", flush=True)
            break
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
    with open(os.path.join(ca.INTERIM_DIR, "count_sample_files.csv"), newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            if r.get("eligible") == "1" and r["full_name"] not in SAMPLED:
                SAMPLED[r["full_name"]] = r["path"]
    done = load_done()
    print(f"{len(projects)} projects; {len(done)} snapshots already recorded; {pr.WORKERS} scanner(s)", flush=True)
    t0 = time.time()
    # Order (dated note 4): main sample and top-up first, then their deferred (slow) projects, then the optional W3
    # extras, then the extras' deferred projects. Deferred main projects come before any extra, so that if time runs
    # out it is the optional extras that are cut, never the largest main-sample projects (fixed 2026-11-20).
    with open(os.path.join(ca.INTERIM_DIR, "count_sample_files_800pages.csv"), newline="", encoding="utf-8") as f:
        main_set = {r["full_name"] for r in csv.DictReader(f) if r.get("eligible") == "1"}
    cut = next((i for i, p in enumerate(projects) if p["role"] == "adopter" and p.get("window") == "W3"
                and p["full_name"] not in main_set), len(projects))

    def normal_pass(part):
        STATE["deferred_pass"] = False
        pr.TIME_LIMIT_S = 30 * 60
        with ThreadPoolExecutor(max_workers=pr.WORKERS) as ex:
            list(ex.map(lambda p: run_project(p, done, a.limit, a.keep_clones), part))

    def deferred_pass(part):
        nonlocal done
        names = {p["full_name"] for p in part} & load_deferred()
        if not names or a.only:
            return
        print(f"\nDeferred pass: {len(names)} project(s), {DEFERRED_LIMIT_S // 60} min per scan", flush=True)
        STATE["deferred_pass"] = True
        pr.TIME_LIMIT_S = DEFERRED_LIMIT_S
        done = {k for k in done if k[0] not in names} | {(r, m) for r, m in done if r in names and not _timed_out(r, m)}
        for p in part:
            if p["full_name"] in names:
                run_project(p, done, a.limit, a.keep_clones)

    normal_pass(projects[:cut])
    deferred_pass(projects[:cut])
    if cut < len(projects):
        # W3 extras stop at 2026-12-01 23:59 local time (dated note 6): projects not started by then are left unscanned
        STATE["extras_deadline"] = datetime(2026, 12, 2, 6, 0)   # dated note 20: moved from 00:00 after an outage
        print(f"\nW3 extras: {len(projects) - cut} project(s), until {STATE['extras_deadline']:%Y-%m-%d %H:%M}", flush=True)
        normal_pass(projects[cut:])
        deferred_pass(projects[cut:])
    print(f"\nfinished in {(time.time() - t0) / 60:.1f} min")


if __name__ == "__main__":
    main()
