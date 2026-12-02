#!/usr/bin/env python3
"""
S1 pilot runner: time SonarQube scans on the 5 projects in results/pilot_repos.txt.
Protocol: pipeline/s1_pilot_protocol.md. Records TIME and SIZE only. It never reads warnings, complexity,
duplication or any other quality metric, so no study outcome is computed.

For each project: clone (full history) into C:\\scan-data\\clones, then for each month-end from 2026-01 to
2026-10 check out the last commit on or before that day and scan it, as the authors' package does
(scripts/run_sonarqube.py): one SonarQube project per repository, the month as the project "version",
flags sonar.sources=., sonar.java.binaries=., sonar.scm.disabled=true.
The scanner runs in Docker (image pinned by digest) on the same network as the SonarQube container.

Resumable: every finished scan is a row in data/interim/pilot_timings.csv and is skipped on rerun.
USAGE:
  python pipeline/s1_pilot_runner.py                         # all projects, per the protocol
  python pipeline/s1_pilot_runner.py --only mopidy/mopidy-spotify --limit 1   # smoke test
  python pipeline/s1_pilot_runner.py --summarize             # write results/s1_pilot_summary.txt
Needs: SonarQube container 'sonarqube' on Docker network 'scan-net', SONAR_TOKEN in .env.
"""
import argparse
import csv
import ctypes
import os
import re
import shutil
import statistics
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date, datetime, timedelta, timezone

import requests

import count_adopters as ca   # token loading from .env

IS_WIN = os.name == "nt"
# Windows (the laptop) keeps its paths; on Linux (the cloud helper) tools live under ~/scan-data (added 2026-11-21)
SCAN_DIR = r"C:\scan-data" if IS_WIN else os.path.expanduser("~/scan-data")
CLONES = os.path.join(SCAN_DIR, "clones")
SONAR = "http://127.0.0.1:9000"
NETWORK = "scan-net"
SCANNER_IMAGE = "sonarsource/sonar-scanner-cli@sha256:6e6eca4d552695a98fb7dab84f0c1bd0885ebbfe272654d1552e24bd7f452d51"
# Native mode (--native): portable tools on Windows, no Docker and no WSL. Same SonarQube 25.4.0.105899 files,
# copied out of the Docker image, with the same scanner version (8.4.0.16527).
TOOLS = os.path.join(SCAN_DIR, "tools")
SCANNER_BAT = os.path.join(TOOLS, "sonar-scanner", "bin", "sonar-scanner.bat" if IS_WIN else "sonar-scanner")
NODE_EXE = os.path.join(TOOLS, "node22", "node.exe") if IS_WIN else os.path.join(TOOLS, "node22", "bin", "node")
NATIVE = False
WORKERS = 1                  # projects scanned at the same time (--workers); each scan needs about 1-2 GB of memory
CSV_LOCK = threading.Lock()  # one thread writes the timings file at a time
TIME_LIMIT_S = 30 * 60
MIN_FREE_GB = 50 if IS_WIN else 6   # the cloud helper has a 30 GB disk; clones are deleted after each project
MIN_AVAILABLE_GB = 1.5       # before each scan, wait until at least this much memory is available
BUDGET_HOURS = 100            # set before any timing was read (protocol, 2026-11-19)
MONTHS = [(2026, m) for m in range(1, 11)]
LARGE_FIRST = [(2026, 1), (2026, 5), (2026, 10)]   # snapshots for the very large project, first
LARGE_OK_SECONDS = 10 * 60                          # "well inside the limit" for continuing the rest
TIMINGS = os.path.join(ca.INTERIM_DIR, "pilot_timings.csv")
FIELDS = ["repo", "slot", "language", "month", "commit", "commit_date", "checkout_s", "scanner_s", "ce_wait_s",
          "ce_exec_s", "total_s", "ncloc", "languages", "sonarqube_mem", "status", "note", "finished_at"]


class _MemStatus(ctypes.Structure):
    _fields_ = [("dwLength", ctypes.c_ulong), ("dwMemoryLoad", ctypes.c_ulong),
                ("ullTotalPhys", ctypes.c_ulonglong), ("ullAvailPhys", ctypes.c_ulonglong),
                ("ullTotalPageFile", ctypes.c_ulonglong), ("ullAvailPageFile", ctypes.c_ulonglong),
                ("ullTotalVirtual", ctypes.c_ulonglong), ("ullAvailVirtual", ctypes.c_ulonglong),
                ("ullAvailExtendedVirtual", ctypes.c_ulonglong)]


def available_gb():
    """Physical memory the system can hand out right now (free plus cache), in GB."""
    if not IS_WIN:
        with open("/proc/meminfo") as f:
            for line in f:
                if line.startswith("MemAvailable:"):
                    return int(line.split()[1]) / 1e6
        return 99.0
    m = _MemStatus()
    m.dwLength = ctypes.sizeof(_MemStatus)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.ullAvailPhys / 1e9


def wait_for_memory(min_gb=None, max_wait_s=1800):
    """Do not start a scan into a memory squeeze: wait (up to 30 min) until enough is available."""
    min_gb = MIN_AVAILABLE_GB if min_gb is None else min_gb
    t0, noted = time.time(), False
    while available_gb() < min_gb and time.time() - t0 < max_wait_s:
        if not noted:
            print(f"    waiting for memory: {available_gb():.1f} GB available, need {min_gb} GB", flush=True)
            noted = True
        time.sleep(15)
    if noted:
        print(f"    waited {time.time() - t0:.0f}s; {available_gb():.1f} GB available now", flush=True)


def kill_leftover_scanners():
    """A stopped run can leave its scanner container running; stop any such leftovers."""
    if NATIVE:
        return
    p = run(["docker", "ps", "--filter", "name=scanner-", "-q"], timeout=60)
    for cid in p.stdout.split():
        run(["docker", "kill", cid], timeout=60)
        print(f"  stopped a leftover scanner container ({cid[:12]})", flush=True)


def month_end(y, m):
    nxt = date(y + (m == 12), (m % 12) + 1, 1)
    return nxt - timedelta(days=1)


def read_repos():
    """Parse results/pilot_repos.txt -> list of dicts (slot, language, full_name, url)."""
    repos, cur = [], None
    with open(os.path.join(ca.RESULTS_DIR, "pilot_repos.txt"), encoding="utf-8") as f:
        for line in f:
            m = re.match(r"^(small|medium|very large)\s+(\S+)\s+(\S+/\S+)\s+stars", line)
            if m:
                cur = {"slot": m.group(1), "language": m.group(2), "full_name": m.group(3)}
            m = re.match(r"^\s+clone:\s+(\S+)", line)
            if m and cur:
                cur["url"] = m.group(1)
                repos.append(cur)
                cur = None
    return repos


def run(cmd, cwd=None, timeout=None, env=None):
    # UTF-8 with replacement: the Windows default code page crashed on a byte in one project's output (2026-11-21)
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace",
                          timeout=timeout, env=env)


def git(path, *args, timeout=1800):
    return run(["git", "-c", "core.longpaths=true", *args], cwd=path, timeout=timeout)


def rm_tree(path):
    """Delete a folder, also when it holds paths over Windows' 260-character limit (the \\\\?\\ prefix lifts it; without
    it shutil.rmtree fails with WinError 145 on deep test folders, as with dagster and PlayGround on 2026-11-30)."""
    p = os.path.abspath(path)
    if IS_WIN and not p.startswith("\\\\?\\"):
        p = "\\\\?\\" + p
    shutil.rmtree(p, onerror=lambda f, q, e: (os.chmod(q, 0o700), f(q)))


def ensure_clone(r):
    path = os.path.join(CLONES, r["full_name"].replace("/", "__"))
    if os.path.isdir(os.path.join(path, ".git")) and git(path, "rev-parse", "--verify", "--quiet", "origin/HEAD").returncode != 0:
        # left half-done by a kill during an earlier clone: start again (2026-11-28 review; otherwise every month
        # would look like "no commit yet")
        print(f"  {r['full_name']}: earlier clone is incomplete; cloning again", flush=True)
        rm_tree(path)
    if not os.path.isdir(os.path.join(path, ".git")):
        t0 = time.time()
        os.makedirs(CLONES, exist_ok=True)
        # core.autocrlf=false keeps files exactly as committed (LF), as on the authors' Linux machine
        while True:
            p = run(["git", "-c", "core.longpaths=true", "clone", "--quiet", "--config", "core.autocrlf=false", "--config", "core.longpaths=true",
                     r["url"], path], timeout=3600)
            # dated note 20: GitHub unreachable is a network failure, not a project failure; wait and try again
            if p.returncode != 0 and any(s in p.stderr for s in ("Could not resolve host", "Failed to connect",
                                                                    "Could not connect to server")):
                print(f"  {r['full_name']}: GitHub unreachable; waiting 60s and retrying", flush=True)
                if os.path.isdir(path):
                    rm_tree(path)
                time.sleep(60)
                continue
            break
        if p.returncode != 0:
            raise RuntimeError("clone failed: " + p.stderr[-300:])
        print(f"  cloned {r['full_name']} in {time.time() - t0:.0f}s")
    return path


def commit_for(path, y, m):
    end = month_end(y, m)
    # origin/HEAD, not HEAD: a killed earlier run can leave HEAD parked on an old snapshot, which made later
    # months look unchanged and get wrongly skipped (found 2026-11-19)
    p = git(path, "rev-list", "-1", f"--before={end.isoformat()}T23:59:59Z", "origin/HEAD")
    if p.returncode != 0:
        raise RuntimeError(f"git rev-list failed: {p.stderr[-200:]}")   # never treated as "no commit yet" (2026-11-28)
    sha = p.stdout.strip()
    if not sha:
        return None, None
    d = git(path, "show", "-s", "--format=%cI", sha).stdout.strip()
    return sha, d


def auth():
    return (os.environ["SONAR_TOKEN"], "")


def wait_queue_idle(limit_s=900):
    if WORKERS > 1:
        return True   # parallel mode: scans overlap on purpose, so do not wait for an empty server queue
    t0 = time.time()
    while time.time() - t0 < limit_s:
        try:
            j = requests.get(SONAR + "/api/ce/activity_status", auth=auth(), timeout=20).json()
            if j.get("pending", 0) == 0 and j.get("inProgress", 0) == 0:
                return True
        except requests.RequestException:
            pass
        time.sleep(3)
    return False


def sonar_mem():
    if NATIVE and not IS_WIN:
        p = run(["docker", "stats", "--no-stream", "--format", "{{.MemUsage}}", "sonarqube"], timeout=60)
        return p.stdout.strip()
    if NATIVE:
        ps = ("(Get-Process java -ErrorAction SilentlyContinue | Where-Object { $_.Path -like '" + TOOLS +
              "\\jre21\\*' } | Measure-Object WorkingSet64 -Sum).Sum/1GB")
        p = run(["powershell", "-NoProfile", "-Command", ps], timeout=60)
        try:
            return f"{float(p.stdout.strip()):.2f} GB (native SonarQube java processes)"
        except ValueError:
            return ""
    p = run(["docker", "stats", "--no-stream", "--format", "{{.MemUsage}}", "sonarqube"], timeout=60)
    return p.stdout.strip()


def run_native(cmd, cwd, timeout, env):
    """Run the scanner on Windows. On timeout kill the whole process tree (the .bat starts Java beneath it)."""
    proc = subprocess.Popen(cmd, cwd=cwd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, env=env,
                            encoding="utf-8", errors="replace",
                            start_new_session=not IS_WIN)
    try:
        out, err = proc.communicate(timeout=timeout)
    except subprocess.TimeoutExpired:
        if IS_WIN:
            subprocess.run(["taskkill", "/PID", str(proc.pid), "/T", "/F"], capture_output=True)
        else:
            import signal
            os.killpg(proc.pid, signal.SIGKILL)
        proc.communicate()
        raise
    return subprocess.CompletedProcess(cmd, proc.returncode, out, err)


def scan_one(r, path, y, m, sha, cdate):
    """Check out, scan, wait for the server, read size only. Returns a result row."""
    key = "pilot_" + r["full_name"].replace("/", "_")
    month = f"{y}-{m:02d}"
    row = {"repo": r["full_name"], "slot": r["slot"], "language": r["language"], "month": month,
           "commit": sha[:10], "commit_date": cdate, "status": "", "note": ""}
    t0 = time.time()
    git(path, "reset", "--hard", "--quiet")
    git(path, "clean", "-fdxq")
    p = git(path, "checkout", "-f", "--quiet", sha)
    row["checkout_s"] = round(time.time() - t0, 1)
    if p.returncode != 0:
        row.update(status="failed", note="checkout: " + p.stderr[-200:])
        return row
    wait_queue_idle()
    cname = f"scanner-{int(time.time())}"
    flags = [f"-Dsonar.projectKey={key}", f"-Dsonar.projectName={key}", f"-Dsonar.projectVersion={month}",
             "-Dsonar.sources=.", "-Dsonar.java.binaries=.", "-Dsonar.scm.disabled=true"]
    if NATIVE:
        cmd = [SCANNER_BAT, *flags, f"-Dsonar.host.url={SONAR}", f"-Dsonar.nodejs.executable={NODE_EXE}"]
    else:
        cmd = ["docker", "run", "--rm", "--name", cname, "--network", NETWORK,
               "-v", path.replace("\\", "/") + ":/usr/src",
               "-e", "SONAR_TOKEN", "-e", f"SONAR_HOST_URL=http://sonarqube:9000",
               SCANNER_IMAGE, "sonar-scanner", *flags]
    env = {**os.environ}
    t1 = time.time()
    try:
        p = run_native(cmd, path, TIME_LIMIT_S, env) if NATIVE else run(cmd, timeout=TIME_LIMIT_S, env=env)
    except subprocess.TimeoutExpired:
        if not NATIVE:
            run(["docker", "kill", cname], timeout=60)
        row.update(scanner_s=round(time.time() - t1, 1), total_s=round(time.time() - t1, 1),
                   status="timeout", note=f"scanner exceeded {TIME_LIMIT_S // 60} min")
        return row
    row["scanner_s"] = round(time.time() - t1, 1)
    if p.returncode != 0:
        tail = (p.stdout + p.stderr).strip().splitlines()[-4:]
        row.update(total_s=row["scanner_s"], status="failed", note="scanner: " + " | ".join(tail)[-300:])
        return row
    # wait for the server to process the report
    # the scanner prints the server task id (it does not leave report-task.txt in the project folder)
    mt = re.search(r"api/ce/task\?id=([0-9a-fA-F-]+)", p.stdout + p.stderr)
    task_id = mt.group(1) if mt else None
    t2 = time.time()
    state, exec_ms, err = "MISSING", None, ""
    while task_id and time.time() - t1 < TIME_LIMIT_S:
        try:
            t = requests.get(SONAR + "/api/ce/task", params={"id": task_id}, auth=auth(), timeout=30).json()["task"]
        except Exception as e:  # network blip: keep waiting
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
    row["sonarqube_mem"] = sonar_mem()
    if state != "SUCCESS":
        row.update(status="timeout" if state not in ("FAILED", "CANCELED", "MISSING") else "failed",
                   note=f"server task {state}: {err[:200]}")
        return row
    # size only: lines of code and language mix. No quality metrics are requested.
    j = requests.get(SONAR + "/api/measures/component",
                     params={"component": key, "metricKeys": "ncloc,ncloc_language_distribution"},
                     auth=auth(), timeout=30).json()
    meas = {x["metric"]: x["value"] for x in j.get("component", {}).get("measures", [])}
    row["ncloc"] = meas.get("ncloc", "")
    row["languages"] = meas.get("ncloc_language_distribution", "")
    row["status"] = "ok"
    return row


def load_done():
    done = set()
    if os.path.exists(TIMINGS):
        with open(TIMINGS, newline="", encoding="utf-8") as f:
            for row in csv.DictReader(f):
                done.add((row["repo"], row["month"]))
    return done


def append_row(row):
    os.makedirs(ca.INTERIM_DIR, exist_ok=True)
    row["finished_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    with CSV_LOCK:
        new = not os.path.exists(TIMINGS)
        with open(TIMINGS, "a", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
            if new:
                w.writeheader()
            w.writerow(row)


def run_repo(r, limit, done):
    path = ensure_clone(r)
    snaps, last_sha = [], None
    for (y, m) in MONTHS:
        sha, cdate = commit_for(path, y, m)
        if sha is None:
            append_if_new(done, r, f"{y}-{m:02d}", "skipped", "repository has no commit yet by this month-end")
            continue
        if sha == last_sha:
            append_if_new(done, r, f"{y}-{m:02d}", "skipped", "same commit as the previous month; not rescanned")
            continue
        last_sha = sha
        snaps.append((y, m, sha, cdate))
    large = r["slot"] == "very large"
    first = [s for s in snaps if (s[0], s[1]) in LARGE_FIRST] if large else snaps
    rest = [s for s in snaps if s not in first] if large else []
    todo = first[:limit] if limit else first
    for phase, group in (("first", todo), ("rest", rest)):
        if phase == "rest" and not group:
            break
        if phase == "rest":
            ok =[d for d in load_rows() if d["repo"] == r["full_name"] and d["status"] == "ok"
                  and (d["month"] in [f"{y}-{m:02d}" for (y, m) in LARGE_FIRST])]
            if limit or len(ok) < len(first) or any(float(d["total_s"]) > LARGE_OK_SECONDS for d in ok):
                print(f"  {r['full_name']}: not continuing past the first snapshots (slow, failed, or --limit)")
                break
        for (y, m, sha, cdate) in group:
            month = f"{y}-{m:02d}"
            if (r["full_name"], month) in done:
                continue
            free = shutil.disk_usage("C:\\").free / 1e9
            if free < MIN_FREE_GB:
                sys.exit(f"STOP: only {free:.0f} GB free on C: (limit {MIN_FREE_GB} GB)")
            kill_leftover_scanners()
            wait_for_memory()
            print(f"  scanning {r['full_name']} {month} ({sha[:8]}) ...", flush=True)
            row = scan_one(r, path, y, m, sha, cdate)
            append_row(row)
            done.add((r["full_name"], month))
            print(f"    -> {r['full_name']} {month}: {row['status']} in {row.get('total_s', '?')}s, ncloc {row.get('ncloc', '')} {row.get('note', '')[:120]}",
                  flush=True)


def append_if_new(done, r, month, status, note):
    if (r["full_name"], month) not in done:
        append_row({"repo": r["full_name"], "slot": r["slot"], "language": r["language"], "month": month,
                    "status": status, "note": note})
        done.add((r["full_name"], month))


def load_rows():
    if not os.path.exists(TIMINGS):
        return []
    with open(TIMINGS, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summarize():
    rows = load_rows()
    scans = [r for r in rows if r["status"] in ("ok", "failed", "timeout")]
    ok = [r for r in scans if r["status"] == "ok"]
    L = ["S1 PILOT SUMMARY (generated by pipeline/s1_pilot_runner.py --summarize; do not edit by hand)",
         f"Scans attempted {len(scans)}: ok {len(ok)}, failed {sum(r['status'] == 'failed' for r in scans)}, "
         f"timed out {sum(r['status'] == 'timeout' for r in scans)}; rows skipped (no new commit): "
         f"{sum(r['status'] == 'skipped' for r in rows)}. Only time and size were recorded.", ""]
    L.append(f"{'project':<42}{'slot':<11}{'ok/att':>7}{'median s':>9}{'max s':>8}{'ncloc':>10}  languages")
    for repo in dict.fromkeys(r["repo"] for r in scans):
        rr = [r for r in scans if r["repo"] == repo]
        oks = [r for r in rr if r["status"] == "ok"]
        t = [float(r["total_s"]) for r in oks]
        nc = [int(r["ncloc"]) for r in oks if r["ncloc"]]
        langs = (oks[-1]["languages"] if oks else "")[:60]
        L.append(f"{repo:<42}{rr[0]['slot']:<11}{len(oks):>3}/{len(rr):<3}{(statistics.median(t) if t else 0):>9.0f}"
                 f"{(max(t) if t else 0):>8.0f}{(max(nc) if nc else 0):>10}  {langs}")
    L.append("")
    med = [float(r["total_s"]) for r in ok if r["slot"] == "medium"]
    allt = [float(r["total_s"]) for r in ok]
    if allt:
        a_all = statistics.mean(allt) / 60
        a_med = (statistics.mean(med) / 60) if med else 0
        avg = max(a_all, a_med)
        cost_h = 4 * 10 * avg / 60
        L += ["SAMPLE SIZE ARITHMETIC (rule fixed in the protocol before any timing was read)",
              f"  mean minutes per scan: all five projects {a_all:.1f}; medium projects {a_med:.1f}; used (the larger) {avg:.1f}",
              f"  one adopter + 3 lookalikes = 4 projects x 10 snapshots = 40 scans = {cost_h:.1f} hours",
              f"  budget {BUDGET_HOURS} h -> affordable adopters about {BUDGET_HOURS / cost_h:.0f}",
              "  (below about 150: use the proposal's fallback, a smaller sample and RQ3 as a description only)"]
    out = os.path.join(ca.RESULTS_DIR, "s1_pilot_summary_native.txt" if NATIVE else "s1_pilot_summary.txt")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print("\n".join(L) + f"\n\nWrote {out}")


def main():
    global NATIVE, TIMINGS, WORKERS
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--workers", type=int, default=1,
                    help="how many projects to scan at once (default 1). Each needs about 1-2 GB of memory")
    ap.add_argument("--only", help="owner/name of one project")
    ap.add_argument("--limit", type=int, default=0, help="scan only this many snapshots per project (smoke test)")
    ap.add_argument("--summarize", action="store_true")
    ap.add_argument("--native", action="store_true",
                    help="use the portable Windows tools (no Docker); timings go to pilot_timings_native.csv")
    a = ap.parse_args()
    WORKERS = max(1, a.workers)
    if a.native:
        NATIVE = True
        TIMINGS = os.path.join(ca.INTERIM_DIR, "pilot_timings_native.csv")
    if a.summarize:
        return summarize()
    ca.load_env()
    if not os.environ.get("SONAR_TOKEN"):
        sys.exit("SONAR_TOKEN missing from .env")
    done = load_done()
    kill_leftover_scanners()
    repos = [r for r in read_repos() if not a.only or r["full_name"] == a.only]

    def work(r):
        print(f"{r['slot']} {r['language']} {r['full_name']}", flush=True)
        try:
            run_repo(r, a.limit, done)
        except Exception as e:
            print(f"  ERROR on {r['full_name']}: {e}")
            append_if_new(done, r, "error", "failed", str(e)[:250])

    t_start = time.time()
    if WORKERS > 1:
        with ThreadPoolExecutor(max_workers=WORKERS) as ex:   # one project per thread; its snapshots stay in order
            list(ex.map(work, repos))
    else:
        for r in repos:
            work(r)
    print(f"\nwall-clock time for this run: {(time.time() - t_start) / 60:.1f} min with {WORKERS} worker(s)")
    summarize()


if __name__ == "__main__":
    main()
