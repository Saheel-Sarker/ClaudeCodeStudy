#!/usr/bin/env python3
"""
Counting pass (step S3, part 1): how many eligible Claude Code adopters exist, per window?

It computes NO outcomes (no warnings, complexity, commits, lines). It only counts and dates.

Plan (each stage can be run alone with --stage; every GitHub answer is cached, so you can stop
with Ctrl-C and rerun):
  count   Cut the search "filename:CLAUDE.md" into file-size slices until every slice has at most
          1000 results (GitHub shows no more than 1000 per search). Splits a slice in half and asks
          again. This is the paper's own method (Section 3.1.2). Slow step: code search allows
          about 10 requests a minute.
  sample  Pick random result pages across all slices, fetch them, and keep a few random files from
          each page. Every kept file knows how likely it was to be picked (its weight).
  repos   For the sampled repos: look up stars, fork, archived, language, created date; for those with
          >= 10 stars and not a fork, find the date of the first commit touching that CLAUDE.md.
  report  Apply the pre-registered rules, print a count table after EVERY filter, and write
          results/count_pass_summary.txt and data/interim/count_sample_files.csv.

Rules used (prereg/rq3_windows.md): windows W1-W3 adoption dates, outcome cutoff 2026-10-01 with
>= 4 months of follow-up; exploratory W4 with cutoff 2026-11-01 and >= 1 month; >= 6 months of
repo history before adoption; >= 10 stars; non-fork. Language and archived are RECORDED, not filtered.

USAGE (needs Python 3 and `pip install requests`; the token is read from .env, never printed):
  python pipeline/count_adopters.py --stage count --max-count-requests 100   # a first look at speed
  python pipeline/count_adopters.py                                          # all stages
Caches: data/raw/count/ (git-ignored). Nothing is edited by hand.

Known limits (also printed in the report):
- Unit = file, not repo. A repo with several CLAUDE.md files is more likely to be sampled, and its
  adoption date is taken from the sampled file's own path, not necessarily the shallowest one.
- Files in a size slice with more than 1000 hits that cannot be split further (same exact size)
  are only partly reachable. The report says how many files that is.
- Results inside a slice come back in an order GitHub chooses. We assume it is unrelated to
  adoption date.
- Pages are clusters (files on one page have similar sizes), so the intervals come from a
  bootstrap over pages, not from a simple proportion formula.
"""
import argparse
import csv
import json
import math
import os
import random
import sys
import time
from collections import Counter
from datetime import date, datetime

import requests

API = "https://api.github.com"
S = requests.Session()
SLEEP_CODE = 6.5    # code search: stay under 10 requests a minute
SLEEP_CORE = 0.5

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE_DIR = os.path.join(ROOT, "data", "raw", "count")
INTERIM_DIR = os.path.join(ROOT, "data", "interim")
RESULTS_DIR = os.path.join(ROOT, "results")

SIZE_MAX = 500000   # bytes; the old script's largest bucket also ended here
LEAF_MAX = 1000     # most results GitHub lets one search show

# Pre-registered (prereg/rq3_windows.md sections 4 and 5)
WINDOWS = [("W1", date(2025, 3, 1), date(2025, 9, 28)),
           ("W2", date(2025, 9, 29), date(2026, 2, 4)),
           ("W3", date(2026, 2, 5), date(2026, 6, 1)),
           ("W4", date(2026, 6, 2), date(2026, 9, 30))]
CUTOFF = {"W1": date(2026, 10, 1), "W2": date(2026, 10, 1), "W3": date(2026, 10, 1), "W4": date(2026, 11, 1)}
MIN_POST = {"W1": 4, "W2": 4, "W3": 4, "W4": 1}
MIN_PRE = 6
MIN_STARS = 10

FUNNEL = [  # (property name, label)
    ("sampled", "sampled files"),
    ("repo_found", "repo still exists"),
    ("star_ok", ">= 10 stars and not a fork"),
    ("dated", "adoption date found"),
    ("in_window", "adopted inside W1-W4 dates"),
    ("pre_ok", ">= 6 months of history before adoption"),
    ("eligible", "enough follow-up (4 months; W4: 1 month) = ELIGIBLE"),
]
PROPS = [p for p, _ in FUNNEL] + [f"elig_{w}" for w, _, _ in WINDOWS] + ["elig_archived"]


# ----------------------------------------------------------------------------- helpers
def load_env():
    """Read KEY=VALUE lines from .env into the environment. Never prints values."""
    p = os.path.join(ROOT, ".env")
    if os.path.exists(p):
        with open(p, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    os.environ.setdefault(k.strip(), v.strip())


def init_session():
    load_env()
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("GITHUB_TOKEN not found. Put GITHUB_TOKEN=... in .env (git-ignored).")
    S.headers.update({"Authorization": f"Bearer {token}",
                      "Accept": "application/vnd.github+json",
                      "X-GitHub-Api-Version": "2022-11-28"})


def get(url, **params):
    """GET with retry. Waits out rate limits. Returns a Response, or None for 404/409/422."""
    limited, errors = 0, 0
    while True:
        try:
            r = S.get(url, params=params or None, timeout=60)
        except requests.RequestException as e:
            errors += 1
            if errors > 8:
                raise
            print(f"  network error ({type(e).__name__}), retrying", file=sys.stderr)
            time.sleep(10 * errors)
            continue
        if r.status_code in (403, 429):
            text = (r.text or "").lower()
            if "rate limit" in text or "abuse" in text or r.headers.get("Retry-After"):
                limited += 1
                if limited > 60:
                    raise RuntimeError("rate limited too long: " + url)
                wait = r.headers.get("Retry-After")
                if wait:
                    wait = int(wait)
                else:
                    reset = int(r.headers.get("X-RateLimit-Reset", time.time() + 60))
                    wait = max(5, reset - int(time.time()) + 2)
                print(f"  rate limited, sleeping {min(wait, 120)}s", file=sys.stderr)
                time.sleep(min(wait, 120))
                continue
        if r.status_code in (408, 500, 502, 503, 504):
            errors += 1
            if errors > 8:
                r.raise_for_status()
            print(f"  GitHub server error {r.status_code}, retrying", file=sys.stderr)
            time.sleep(10 * errors)
            continue
        if r.status_code in (404, 409, 422, 451):
            return None
        r.raise_for_status()
        return r


def months_between(a, b):
    return (b.year - a.year) * 12 + (b.month - a.month)


def parse_dt(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


class Cache:
    """A small JSON dictionary on disk, saved every few writes and on demand."""
    def __init__(self, name):
        os.makedirs(CACHE_DIR, exist_ok=True)
        self.path = os.path.join(CACHE_DIR, name)
        self.d = {}
        if os.path.exists(self.path):
            with open(self.path, encoding="utf-8") as f:
                self.d = json.load(f)
        self.dirty = 0

    def get(self, k):
        return self.d.get(k)

    def put(self, k, v):
        self.d[k] = v
        self.dirty += 1
        if self.dirty >= 10:
            self.save()

    def save(self):
        tmp = self.path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.d, f)
        os.replace(tmp, self.path)
        self.dirty = 0


# ----------------------------------------------------------------------------- stage: count
def count_range(lo, hi, cache):
    key = f"{lo}-{hi}"
    v = cache.get(key)
    if v is not None:
        return v, False
    r = get(f"{API}/search/code", q=f"filename:CLAUDE.md size:{lo}..{hi}", per_page=1)
    time.sleep(SLEEP_CODE)
    if r is None:
        v = {"n": 0, "failed": True}
    else:
        j = r.json()
        v = {"n": j["total_count"], "incomplete": bool(j.get("incomplete_results"))}
    cache.put(key, v)
    return v, True


def stage_count(max_requests):
    cache = Cache("slice_counts.json")
    leaves, stack, made, t0 = [], [(0, SIZE_MAX)], 0, time.time()
    while stack:
        lo, hi = stack.pop()
        if cache.get(f"{lo}-{hi}") is None and max_requests is not None and made >= max_requests:
            cache.save()
            covered = sum(n for _, _, n in leaves)
            print(f"Stopped after {made} requests (limit). Leaves found so far: {len(leaves)} "
                  f"covering {covered} files; {len(stack) + 1} slices still to check. Rerun to continue.")
            return None
        v, fresh = count_range(lo, hi, cache)
        if fresh:
            made += 1
            if made % 25 == 0:
                rate = made / max(time.time() - t0, 1) * 60
                print(f"  {made} requests this run ({rate:.1f}/min); leaves so far {len(leaves)}")
        n = v["n"]
        if n == 0:
            continue
        if n <= LEAF_MAX or lo == hi:
            leaves.append((lo, hi, n))
            continue
        mid = (lo + hi) // 2
        stack.append((mid + 1, hi))
        stack.append((lo, mid))
    cache.save()
    leaves.sort()
    failed = sum(1 for v in cache.d.values() if v.get("failed"))
    incomplete = sum(1 for v in cache.d.values() if v.get("incomplete"))
    total = sum(n for _, _, n in leaves)
    capped = [(lo, hi, n) for lo, hi, n in leaves if n > LEAF_MAX]
    print(f"Count stage complete: {len(leaves)} slices, {total} CLAUDE.md files in total "
          f"({made} new requests; {failed} failed; {incomplete} marked incomplete by GitHub).")
    print(f"  Files in slices that cannot be split below {LEAF_MAX}: "
          f"{sum(n for _, _, n in capped)} (only {LEAF_MAX} per slice reachable)")
    with open(os.path.join(CACHE_DIR, "leaves.json"), "w", encoding="utf-8") as f:
        json.dump({"leaves": leaves, "failed": failed, "incomplete": incomplete}, f)
    return leaves


def load_leaves():
    p = os.path.join(CACHE_DIR, "leaves.json")
    if not os.path.exists(p):
        sys.exit("Run the count stage to completion first (no leaves.json yet).")
    with open(p, encoding="utf-8") as f:
        return [tuple(x) for x in json.load(f)["leaves"]]


# ----------------------------------------------------------------------------- stage: sample
def all_pages(leaves):
    out = []
    for lo, hi, n in leaves:
        reach = min(n, LEAF_MAX)
        for p in range(1, math.ceil(reach / 100) + 1):
            out.append((lo, hi, p))
    return out


def chosen_pages(leaves, n_pages, seed):
    pages = all_pages(leaves)
    order = list(range(len(pages)))
    random.Random(seed).shuffle(order)       # same seed -> same order, so raising --pages extends the sample
    return pages, [pages[i] for i in order[:n_pages]]


def stage_sample(n_pages, seed):
    leaves = load_leaves()
    pages, chosen = chosen_pages(leaves, n_pages, seed)
    cache = Cache("pages.json")
    todo = [pg for pg in chosen if cache.get(f"{pg[0]}-{pg[1]}|{pg[2]}") is None]
    print(f"Sample stage: {len(pages)} result pages exist; drawing {len(chosen)}; {len(todo)} not cached yet.")
    for i, (lo, hi, p) in enumerate(todo, 1):
        r = get(f"{API}/search/code", q=f"filename:CLAUDE.md size:{lo}..{hi}", per_page=100, page=p)
        time.sleep(SLEEP_CODE)
        items = [[it["repository"]["full_name"], it["path"]] for it in r.json().get("items", [])] if r else []
        cache.put(f"{lo}-{hi}|{p}", {"items": items, "failed": r is None})
        if i % 25 == 0:
            print(f"  {i}/{len(todo)} pages fetched")
    cache.save()


def build_clusters(n_pages, per_page, seed):
    """One cluster per fetched page: its size and the files kept from it."""
    leaves = load_leaves()
    pages, chosen = chosen_pages(leaves, n_pages, seed)
    cache = Cache("pages.json")
    clusters, missing = [], 0
    for lo, hi, p in chosen:
        key = f"{lo}-{hi}|{p}"
        v = cache.get(key)
        if v is None or not v["items"]:
            missing += 1
            continue
        items = v["items"]
        k = min(per_page, len(items))
        picked = random.Random(f"{seed}|{key}").sample(items, k)
        clusters.append({"len": len(items), "k": k, "units": [{"full": a, "path": b} for a, b in picked]})
    return len(pages), clusters, missing, leaves


# ----------------------------------------------------------------------------- stage: repos
def stage_repos(n_pages, per_page, seed):
    _, clusters, _, _ = build_clusters(n_pages, per_page, seed)
    repos, dates = Cache("repos.json"), Cache("adoption_dates.json")
    units = [u for c in clusters for u in c["units"]]
    todo = sorted({u["full"] for u in units if repos.get(u["full"]) is None})
    print(f"Repos stage: {len(units)} sampled files, {len({u['full'] for u in units})} distinct repos, "
          f"{len(todo)} repos not looked up yet.")
    for i, full in enumerate(todo, 1):
        r = get(f"{API}/repos/{full}")
        time.sleep(SLEEP_CORE)
        if r is None:
            repos.put(full, {"gone": True})
        else:
            j = r.json()
            repos.put(full, {"stars": j["stargazers_count"], "fork": j["fork"], "archived": j["archived"],
                             "language": j.get("language"), "created": j["created_at"]})
        if i % 100 == 0:
            print(f"  {i}/{len(todo)} repos looked up")
    repos.save()
    need = sorted({(u["full"], u["path"]) for u in units
                   if repos.get(u["full"]) and not repos.get(u["full"]).get("gone")
                   and repos.get(u["full"])["stars"] >= MIN_STARS and not repos.get(u["full"])["fork"]
                   and dates.get(f"{u['full']}|{u['path']}") is None})
    print(f"  adoption dates still to find: {len(need)}")
    for i, (full, path) in enumerate(need, 1):
        dates.put(f"{full}|{path}", {"date": first_commit_date(full, path)})
        if i % 50 == 0:
            print(f"  {i}/{len(need)} adoption dates found")
    dates.save()


def first_commit_date(full, path):
    """Author date of the oldest commit touching `path`, as YYYY-MM-DD, or None."""
    r = get(f"{API}/repos/{full}/commits", path=path, per_page=1)
    time.sleep(SLEEP_CORE)
    if r is None or not r.json():
        return None
    last = r.links.get("last", {}).get("url")
    if last:
        r = get(last)
        time.sleep(SLEEP_CORE)
        if r is None or not r.json():
            return None
    return parse_dt(r.json()[-1]["commit"]["author"]["date"]).date().isoformat()


# ----------------------------------------------------------------------------- stage: report
def classify(unit, repos, dates):
    """Return ({property: 0/1}, details) for one sampled file, applying the pre-registered rules in order."""
    d = {p: 0 for p in PROPS}
    d["sampled"] = 1
    info = repos.get(unit["full"])
    if not info or info.get("gone"):
        return d, {}
    d["repo_found"] = 1
    det = {"stars": info["stars"], "fork": info["fork"], "archived": info["archived"],
           "language": info["language"], "created": info["created"][:10]}
    if info["stars"] < MIN_STARS or info["fork"]:
        return d, det
    d["star_ok"] = 1
    rec = dates.get(f"{unit['full']}|{unit['path']}")
    ad = rec.get("date") if rec else None
    if not ad:
        return d, det
    d["dated"] = 1
    adate = date.fromisoformat(ad)
    det["adopted"] = ad
    win = next((w for w, s, e in WINDOWS if s <= adate <= e), None)
    if not win:
        return d, det
    d["in_window"] = 1
    det["window"] = win
    pre = months_between(parse_dt(info["created"]).date(), adate)
    det["months_pre"] = pre
    if pre < MIN_PRE:
        return d, det
    d["pre_ok"] = 1
    post = months_between(adate, CUTOFF[win])
    det["months_post"] = post
    if post >= MIN_POST[win]:
        d["eligible"] = 1
        d[f"elig_{win}"] = 1
        d["elig_archived"] = int(info["archived"])
    return d, det


def estimate(clusters, n_total_pages, prop, idx=None):
    """Weighted estimate of the number of files with `prop` over ALL reachable files."""
    idx = range(len(clusters)) if idx is None else idx
    tot = sum(clusters[i]["vals"][prop] * clusters[i]["len"] / clusters[i]["k"] for i in idx)
    return tot * n_total_pages / len(clusters)


def interval(clusters, n_total_pages, prop, reps=1000, seed=7):
    """95% interval from resampling whole pages (clusters) with replacement."""
    rnd = random.Random(seed)
    n = len(clusters)
    ests = sorted(estimate(clusters, n_total_pages, prop, [rnd.randrange(n) for _ in range(n)])
                  for _ in range(reps))
    return ests[int(0.025 * reps)], ests[int(0.975 * reps) - 1]


def stage_report(n_pages, per_page, seed):
    n_total_pages, clusters, missing, leaves = build_clusters(n_pages, per_page, seed)
    repos, dates = Cache("repos.json"), Cache("adoption_dates.json")
    if not clusters:
        sys.exit("No sampled pages yet. Run the sample stage first.")
    rows = []
    for c in clusters:
        c["vals"] = {p: 0 for p in PROPS}
        for u in c["units"]:
            d, det = classify(u, repos, dates)
            for p in PROPS:
                c["vals"][p] += d[p]
            rows.append({"full_name": u["full"], "path": u["path"], **det, **{p: d[p] for p in PROPS}})
    total_files = sum(n for _, _, n in leaves)
    reach_files = sum(min(n, LEAF_MAX) for _, _, n in leaves)
    capped = sum(n for _, _, n in leaves if n > LEAF_MAX)
    n_units = sum(len(c["units"]) for c in clusters)
    L = []

    def say(s=""):
        print(s)
        L.append(s)

    say("COUNT PASS SUMMARY (generated by pipeline/count_adopters.py; do not edit by hand)")
    say(f"Seed {seed}. Pages drawn: {n_pages}; used: {len(clusters)}; empty or failed: {missing}.")
    say(f"CLAUDE.md files found by code search: {total_files} in {len(leaves)} size slices "
        f"({capped} in slices that could not be split below {LEAF_MAX}; {reach_files} reachable).")
    say(f"Sampled files kept: {n_units} from {len(clusters)} pages "
        f"({len({r['full_name'] for r in rows})} distinct repos).")
    say("")
    say("FUNNEL (every filter shown; 'estimated' = scaled up to all reachable files, 95% interval from a")
    say("bootstrap over pages. Unit = file, so repos with several CLAUDE.md files count more than once.)")
    say(f"{'step':<58}{'in sample':>10}{'estimated':>11}{'95% interval':>20}")
    prev = None
    for prop, label in FUNNEL:
        k = sum(r[prop] for r in rows)
        est = estimate(clusters, n_total_pages, prop)
        lo, hi = interval(clusters, n_total_pages, prop)
        drop = f"  (dropped {prev - k} in sample)" if prev is not None else ""
        say(f"{label:<58}{k:>10}{round(est):>11}{f'{round(lo)} - {round(hi)}':>20}{drop}")
        prev = k
    say("")
    say("ELIGIBLE PER WINDOW (same rules; merge rule needs >= 50 TREATED repos per window AFTER matching,")
    say("so these are an upper bound for the pool, not the final counts)")
    for w, s, e in WINDOWS:
        prop = f"elig_{w}"
        k = sum(r[prop] for r in rows)
        est = estimate(clusters, n_total_pages, prop)
        lo, hi = interval(clusters, n_total_pages, prop)
        say(f"  {w} ({s} to {e}): {k} in sample, estimated {round(est)} (95% {round(lo)} - {round(hi)})")
    k_arch = sum(r["elig_archived"] for r in rows)
    say(f"  Of the {sum(r['eligible'] for r in rows)} eligible sampled files, {k_arch} are in archived repos (recorded, not filtered).")
    langs = Counter(r.get("language") or "(none)" for r in rows if r["eligible"])
    say("  Languages among eligible sampled files: " + ", ".join(f"{k} {v}" for k, v in langs.most_common(8)))
    say("")
    say("LIMITS: unit is the file, not the repo; adoption date comes from the sampled file's own path;")
    say("slices over 1000 hits are only partly reachable; GitHub's order inside a slice is assumed unrelated")
    say("to adoption date; this pass computes no outcomes.")

    os.makedirs(INTERIM_DIR, exist_ok=True)
    os.makedirs(RESULTS_DIR, exist_ok=True)
    with open(os.path.join(RESULTS_DIR, "count_pass_summary.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    cols = ["full_name", "path", "stars", "fork", "archived", "language", "created", "adopted", "window",
            "months_pre", "months_post"] + PROPS
    with open(os.path.join(INTERIM_DIR, "count_sample_files.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)
    print("\nWrote results/count_pass_summary.txt and data/interim/count_sample_files.csv")


# ----------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--stage", choices=["count", "sample", "repos", "report", "all"], default="all")
    ap.add_argument("--max-count-requests", type=int, default=None,
                    help="stop the count stage after this many new requests (to look at speed first)")
    ap.add_argument("--pages", type=int, default=500, help="result pages to draw (default 500)")
    ap.add_argument("--per-page", type=int, default=10, help="files kept per page (default 10)")
    ap.add_argument("--seed", type=int, default=834)
    a = ap.parse_args(argv)
    init_session()
    if a.stage in ("count", "all"):
        if stage_count(a.max_count_requests) is None:
            return
    if a.stage in ("sample", "all"):
        stage_sample(a.pages, a.seed)
    if a.stage in ("repos", "all"):
        stage_repos(a.pages, a.per_page, a.seed)
    if a.stage in ("report", "all"):
        stage_report(a.pages, a.per_page, a.seed)


if __name__ == "__main__":
    main()
