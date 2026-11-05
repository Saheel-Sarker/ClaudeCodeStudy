#!/usr/bin/env python3
"""
Feasibility check for the CISC 834 proposal (Claude Code adopters on GitHub).

Produces every number behind the [TODO] slots in proposal.tex:

  N1  CLAUDE.md files found by code search (sum of total_count over size buckets)
  N2  ... of which repos pass: >=10 stars, not a fork, not archived  (sample-based estimate)
  N3  ... of which first CLAUDE.md commit is inside the window AND the repo has
          >= MIN_PRE months of history before and >= MIN_POST months after
  N4  ... of which primary language is TypeScript or Python
  era counts   adopters per era (you choose the era cut dates)
  file sample  length / rule keywords of N sampled CLAUDE.md files (as of adoption + 30 days)
  trailers     how many sampled adopters have Claude commit trailers, and how many name a model
  N5  control pool upper bound (>=10 stars, not archived, recently pushed) per language

Optional (--extras): rough counts for the stretch ideas (Cursor files, pinned model in
.claude/settings.json).

USAGE (run on your own machine; needs Python 3 and `pip install requests`):
  export GITHUB_TOKEN=ghp_xxx        # a classic token with no scopes is enough for public data
  python3 feasibility.py --sample 300 --era-cuts 2025-09-01,2026-01-01
  python3 feasibility.py --help

Outputs (in --out, default current directory):
  sample_repos.csv   one row per sampled repo with every filter flag
  claude_md_sample.csv   one row per sampled CLAUDE.md with length and keyword flags
  trailer_sample.csv one row per sampled adopter with trailer counts
  summary.txt        the same summary that is printed at the end (paste into the proposal)

Notes
- Code search is limited to ~10 requests/minute, so the script sleeps; --sample 300 takes a while.
  It caches finished repos in cache.json, so you can stop (Ctrl-C) and rerun to resume.
- N2-N4 are estimates: the sample's share is scaled to the estimated distinct-repo count. GitHub returns at most 1000 hits per
  query, so the sample is not perfectly random. Report the sample sizes too.
- Heuristics (keywords for "rules") are rough, for feasibility only; the real coding for RQ2
  happens later with a proper codebook.
"""
import argparse
import base64
import csv
import json
import math
import os
import random
import re
import statistics
import sys
import time
from collections import Counter
from datetime import datetime, timedelta, timezone

import requests

API = "https://api.github.com"
S = requests.Session()
SLEEP_CODE_SEARCH = 7.0   # stay under ~10 code-search requests/minute
SLEEP_OTHER = 0.3

# CLAUDE.md size buckets (bytes) to get around the 1000-result cap per query.
BUCKETS = [(0, 500), (501, 1000), (1001, 2000), (2001, 3000), (3001, 5000),
           (5001, 8000), (8001, 12000), (12001, 20000), (20001, 50000), (50001, 500000)]
LANGS = {"TypeScript", "Python"}

KW = {
    "quality": r"\b(tests?|pytest|jest|vitest|lint(?:ing)?|eslint|prettier|ruff|flake8|mypy|typecheck|type-check|coverage|complexity)\b",
    "architecture": r"\b(architecture|structure|director(?:y|ies)|folders?|conventions?|patterns?|layers?|modules?)\b",
    "negative": r"\b(do not|don't|never|must not|avoid)\b",
    "approval": r"\b(ask before|ask first|ask me|confirm|approval|approve|wait for)\b",
}


# ----------------------------------------------------------------------------- helpers
def init_session():
    token = os.environ.get("GITHUB_TOKEN")
    if not token:
        sys.exit("Set GITHUB_TOKEN first (see the usage note at the top of this file).")
    S.headers.update({"Authorization": f"Bearer {token}",
                      "Accept": "application/vnd.github+json",
                      "X-GitHub-Api-Version": "2022-11-28"})


def parse_dt(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def parse_date_arg(s):
    return datetime.strptime(s, "%Y-%m-%d").replace(tzinfo=timezone.utc)


def get(url, **params):
    """GET with retry on rate limits. Returns a Response, or None for 404/409/422."""
    for _ in range(8):
        r = S.get(url, params=params or None, timeout=60)
        if r.status_code in (403, 429):
            text = (r.text or "").lower()
            if "rate limit" in text or "abuse" in text or r.headers.get("Retry-After"):
                wait = r.headers.get("Retry-After")
                if wait:
                    wait = int(wait)
                else:
                    reset = int(r.headers.get("X-RateLimit-Reset", time.time() + 60))
                    wait = max(5, reset - int(time.time()) + 2)
                print(f"  rate limited, sleeping {min(wait, 120)}s", file=sys.stderr)
                time.sleep(min(wait, 120))
                continue
        if r.status_code in (404, 409, 422):
            return None
        r.raise_for_status()
        return r
    raise RuntimeError("too many retries: " + url)


def months_between(a, b):
    return (b.year - a.year) * 12 + (b.month - a.month)


def wilson(k, n, z=1.96):
    """95% Wilson interval for a proportion k/n."""
    if n == 0:
        return (0.0, 0.0)
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - h) / d, (c + h) / d)


def fmt_est(k, n, total):
    """'k/n sampled -> est. X (95% CI lo-hi)' scaled to `total`."""
    lo, hi = wilson(k, n)
    return f"{k}/{n} in sample -> est. {round(k / max(n, 1) * total)} (95% CI {round(lo * total)}-{round(hi * total)})"


# ----------------------------------------------------------------------------- GitHub queries
def code_search_bucket(lo, hi):
    """Return (total_count, {full_name: path}, files_retrieved) for CLAUDE.md files in a size bucket (<=1000 hits)."""
    hits, total, nfiles = {}, 0, 0
    q = f"filename:CLAUDE.md size:{lo}..{hi}"
    for page in range(1, 11):
        r = get(f"{API}/search/code", q=q, per_page=100, page=page)
        if r is None:
            break
        j = r.json()
        total = j.get("total_count", total)
        items = j.get("items", [])
        nfiles += len(items)
        for it in items:
            full, path = it["repository"]["full_name"], it["path"]
            # prefer the shallowest path (root CLAUDE.md) per repo
            if full not in hits or path.count("/") < hits[full].count("/"):
                hits[full] = path
        if len(items) < 100:
            break
        time.sleep(SLEEP_CODE_SEARCH)
    time.sleep(SLEEP_CODE_SEARCH)
    return total, hits, nfiles


def total_count(endpoint, q):
    r = get(f"{API}/{endpoint}", q=q, per_page=1)
    time.sleep(SLEEP_CODE_SEARCH if endpoint == "search/code" else 2.5)
    return r.json().get("total_count") if r else None


def repo_info(full):
    r = get(f"{API}/repos/{full}")
    time.sleep(SLEEP_OTHER)
    if r is None:
        return None
    j = r.json()
    return {"stars": j["stargazers_count"], "fork": j["fork"], "archived": j["archived"],
            "language": j.get("language"), "created": j["created_at"], "pushed": j.get("pushed_at")}


def first_commit_date(full, path):
    """Date of the oldest commit that touched `path` (author date), or None."""
    r = get(f"{API}/repos/{full}/commits", path=path, per_page=1)
    time.sleep(SLEEP_OTHER)
    if r is None or not r.json():
        return None
    last = r.links.get("last", {}).get("url")
    if last:
        r = get(last)
        time.sleep(SLEEP_OTHER)
        if r is None or not r.json():
            return None
    return parse_dt(r.json()[-1]["commit"]["author"]["date"])


def file_text_at(full, path, when):
    """Content of `path` as of date `when` (latest commit touching it on/before that date)."""
    r = get(f"{API}/repos/{full}/commits", path=path, until=when.strftime("%Y-%m-%dT%H:%M:%SZ"), per_page=1)
    time.sleep(SLEEP_OTHER)
    if r is None or not r.json():
        return None
    sha = r.json()[0]["sha"]
    r = get(f"{API}/repos/{full}/contents/{path}", ref=sha)
    time.sleep(SLEEP_OTHER)
    if r is None:
        return None
    j = r.json()
    if isinstance(j, dict) and j.get("content"):
        return base64.b64decode(j["content"]).decode("utf-8", errors="replace")
    return None


def recent_commits(full, n=100):
    r = get(f"{API}/repos/{full}/commits", per_page=n)
    time.sleep(SLEEP_OTHER)
    return r.json() if r else []


# ----------------------------------------------------------------------------- analysis
def classify_file(text):
    lines = text.splitlines()
    out = {"lines": len(lines),
           "headings": sum(1 for l in lines if l.lstrip().startswith("#")),
           "pointer_only": len(lines) <= 5 and "AGENTS.md" in text}
    for k, pat in KW.items():
        out[k] = bool(re.search(pat, text, re.I))
    return out


def scan_trailers(commits):
    res = {"commits": len(commits), "claude_trailer": 0, "model_named": 0, "generated_footer": 0,
           "reverts": 0, "bugfix_msgs": 0, "trailer_authors": set(), "models": Counter()}
    for c in commits:
        msg = (c.get("commit") or {}).get("message", "") or ""
        first = msg.splitlines()[0] if msg else ""
        m = re.search(r"co-authored-by:\s*(claude[^<\n]*)", msg, re.I)
        if m:
            res["claude_trailer"] += 1
            name = m.group(1).strip()
            if re.search(r"opus|sonnet|haiku", name, re.I):
                res["model_named"] += 1
                res["models"][name] += 1
            author = ((c.get("author") or {}).get("login")
                      or (c.get("commit") or {}).get("author", {}).get("name") or "?")
            res["trailer_authors"].add(author)
        if re.search(r"generated with .*claude", msg, re.I):
            res["generated_footer"] += 1
        if first.lower().startswith("revert"):
            res["reverts"] += 1
        if re.search(r"\b(fix|bug|hotfix)\b", first, re.I):
            res["bugfix_msgs"] += 1
    return res


def era_of(d, cuts):
    for i, c in enumerate(cuts):
        if d < c:
            return i + 1
    return len(cuts) + 1


def load_json(path):
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    return {}


def save_json(path, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f)


def write_csv(path, rows):
    if not rows:
        return
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


# ----------------------------------------------------------------------------- main
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sample", type=int, default=300, help="repos to inspect in detail (default 300)")
    ap.add_argument("--files-sample", type=int, default=25, help="CLAUDE.md files to read (default 25)")
    ap.add_argument("--trailer-sample", type=int, default=30, help="adopters to scan for trailers (default 30)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--win-start", default="2025-03-01", help="adoption window start (YYYY-MM-DD)")
    ap.add_argument("--win-end", default="2026-04-01", help="adoption window end")
    ap.add_argument("--cutoff", default="2026-10-01", help="end of the outcome window")
    ap.add_argument("--min-pre", type=int, default=6, help="min months of history before adoption")
    ap.add_argument("--min-post", type=int, default=6, help="min months of follow-up after adoption")
    ap.add_argument("--era-cuts", default="", help="comma-separated era boundaries, e.g. 2025-09-01,2026-01-01")
    ap.add_argument("--control-pushed-after", default="2026-06-01")
    ap.add_argument("--extras", action="store_true", help="also run rough counts for the stretch ideas")
    ap.add_argument("--out", default=".", help="output directory")
    a = ap.parse_args(argv)

    init_session()
    os.makedirs(a.out, exist_ok=True)
    win_start, win_end, cutoff = parse_date_arg(a.win_start), parse_date_arg(a.win_end), parse_date_arg(a.cutoff)
    era_cuts = [parse_date_arg(x) for x in a.era_cuts.split(",") if x.strip()]
    lines_out = []

    def say(s=""):
        print(s)
        lines_out.append(s)

    # ---- Step 1: code search ---------------------------------------------------------------
    print("Step 1/5: code search for CLAUDE.md (size buckets) ...")
    n1, pool, nfiles = 0, {}, 0
    for lo, hi in BUCKETS:
        t, hits, nf = code_search_bucket(lo, hi)
        print(f"  size {lo}-{hi}: total_count={t}, retrievable={len(hits)}")
        n1 += t
        nfiles += nf
        for full, path in hits.items():
            if full not in pool or path.count("/") < pool[full].count("/"):
                pool[full] = path
    print(f"  distinct repos retrievable: {len(pool)}")
    # N1 counts files, and many repos have several CLAUDE.md files. Scale by the
    # repos-per-file ratio among retrieved hits to estimate distinct repos.
    repos_est = round(n1 * len(pool) / nfiles) if nfiles else n1

    # ---- Step 2: filter sample --------------------------------------------------------------
    print(f"Step 2/5: inspecting a random sample of {min(a.sample, len(pool))} repos ...")
    random.seed(a.seed)
    sample = random.sample(sorted(pool), min(a.sample, len(pool)))
    cache_path = os.path.join(a.out, "cache.json")
    cache = load_json(cache_path)
    rows = []
    for i, full in enumerate(sample, 1):
        if full in cache:
            # window/history flags depend on CLI args, so recompute them for cached rows
            row = dict(cache[full])
            adopt = parse_dt(row["adopted"] + "T00:00:00Z") if row["adopted"] else None
            if adopt:
                row["months_post"] = months_between(adopt, cutoff)
            ok3 = (bool(adopt) and win_start <= adopt <= win_end
                   and row["months_pre"] >= a.min_pre and row["months_post"] >= a.min_post)
            row["ok_window_history"] = ok3
            row["ok_lang"] = ok3 and row["language"] in LANGS
            row["era"] = era_of(adopt, era_cuts) if ok3 else ""
            rows.append(row)
            continue
        info = repo_info(full)
        if not info:
            continue
        ok2 = info["stars"] >= 10 and not info["fork"] and not info["archived"]
        adopt = first_commit_date(full, pool[full]) if ok2 else None
        created = parse_dt(info["created"])
        in_window = bool(adopt) and win_start <= adopt <= win_end
        pre = months_between(created, adopt) if adopt else None
        post = months_between(adopt, cutoff) if adopt else None
        ok3 = in_window and pre >= a.min_pre and post >= a.min_post
        ok4 = ok3 and info["language"] in LANGS
        row = {"full_name": full, "path": pool[full], "stars": info["stars"], "fork": info["fork"],
               "archived": info["archived"], "language": info["language"], "created": created.date().isoformat(),
               "adopted": adopt.date().isoformat() if adopt else "", "months_pre": pre, "months_post": post,
               "ok_filter": ok2, "ok_window_history": ok3, "ok_lang": ok4,
               "era": era_of(adopt, era_cuts) if (ok3 and adopt) else ""}
        rows.append(row)
        cache[full] = row
        if i % 25 == 0:
            save_json(cache_path, cache)
            print(f"  {i}/{len(sample)} done")
    save_json(cache_path, cache)
    write_csv(os.path.join(a.out, "sample_repos.csv"), rows)

    n = len(rows)
    k2 = sum(r["ok_filter"] for r in rows)
    k3 = sum(r["ok_window_history"] for r in rows)
    k4 = sum(r["ok_lang"] for r in rows)
    month_hist = Counter(r["adopted"][:7] for r in rows if r["ok_filter"] and r["adopted"])

    # ---- Step 3: CLAUDE.md content sample ---------------------------------------------------
    print("Step 3/5: reading a sample of CLAUDE.md files (as of adoption + 30 days) ...")
    eligible = [r for r in rows if r["ok_window_history"]]
    random.seed(a.seed + 1)
    file_rows = []
    for r in random.sample(eligible, min(a.files_sample, len(eligible))):
        when = parse_dt(r["adopted"] + "T00:00:00Z") + timedelta(days=30)
        text = file_text_at(r["full_name"], r["path"], when)
        if text is None:
            continue
        c = classify_file(text)
        file_rows.append({"full_name": r["full_name"], "adopted": r["adopted"], **c})
    write_csv(os.path.join(a.out, "claude_md_sample.csv"), file_rows)

    # ---- Step 4: trailer sample -------------------------------------------------------------
    print("Step 4/5: scanning recent commits of sampled adopters for Claude trailers ...")
    random.seed(a.seed + 2)
    tr_rows, models = [], Counter()
    for r in random.sample(eligible, min(a.trailer_sample, len(eligible))):
        t = scan_trailers(recent_commits(r["full_name"]))
        models.update(t["models"])
        tr_rows.append({"full_name": r["full_name"], "commits": t["commits"],
                        "claude_trailer": t["claude_trailer"], "model_named": t["model_named"],
                        "generated_footer": t["generated_footer"],
                        "trailer_authors": len(t["trailer_authors"]),
                        "reverts": t["reverts"], "bugfix_msgs": t["bugfix_msgs"]})
    write_csv(os.path.join(a.out, "trailer_sample.csv"), tr_rows)

    # ---- Step 5: control pool ---------------------------------------------------------------
    print("Step 5/5: control pool upper bound ...")
    controls = {}
    for lang in sorted(LANGS):
        controls[lang] = total_count("search/repositories",
                                     f"stars:>=10 archived:false language:{lang} pushed:>{a.control_pushed_after}")

    extras = {}
    if a.extras:
        print("Extras: rough counts for the stretch ideas ...")
        for label, endpoint, q in [
            ("Cursor .cursorrules files", "search/code", "filename:.cursorrules"),
            ("Cursor .cursor/rules *.mdc files", "search/code", "path:.cursor/rules extension:mdc"),
            ("Repos with .claude/settings.json mentioning a model", "search/code", 'path:.claude filename:settings.json "model"'),
        ]:
            try:
                extras[label] = total_count(endpoint, q)
            except Exception as e:  # keep going; these are optional
                extras[label] = f"failed ({e})"

    # ---- Summary ----------------------------------------------------------------------------
    say()
    say("=" * 70)
    say("FEASIBILITY SUMMARY (paste the numbers into the [TODO] slots of proposal.tex)")
    say("=" * 70)
    say(f"Window: adoption {a.win_start} to {a.win_end}; >= {a.min_pre} months before, >= {a.min_post} months after (cutoff {a.cutoff})")
    say(f"N1  CLAUDE.md files found by code search (total_count, summed): {n1}")
    say(f"    est. distinct repos (N1 x {len(pool)} repos / {nfiles} retrieved files): {repos_est}")
    say(f"    distinct repos retrievable (<=1000 per size bucket): {len(pool)}; sampled: {n}")
    say(f"N2  >=10 stars, non-fork, not archived : {fmt_est(k2, n, repos_est)}")
    say(f"N3  first commit in window + history    : {fmt_est(k3, n, repos_est)}")
    say(f"N4  ... TypeScript or Python            : {fmt_est(k4, n, repos_est)}")
    if era_cuts:
        say("Adopters per era (among N3, sample counts -> est.):")
        for e in range(1, len(era_cuts) + 2):
            ke = sum(1 for r in rows if r["era"] == e)
            lo_d = "start" if e == 1 else era_cuts[e - 2].date().isoformat()
            hi_d = "end" if e == len(era_cuts) + 1 else era_cuts[e - 1].date().isoformat()
            say(f"    era {e} ({lo_d} .. {hi_d}): {fmt_est(ke, n, repos_est)}")
    else:
        say("No --era-cuts given. Adoptions per month in the sample (use release notes to choose cuts, then rerun):")
        for m in sorted(month_hist):
            say(f"    {m}: {month_hist[m]}")
    say()
    if file_rows:
        ls = [f["lines"] for f in file_rows]
        say(f"CLAUDE.md sample (n={len(file_rows)}): lines min {min(ls)}, median {statistics.median(ls)}, max {max(ls)}")
        for key in ("quality", "architecture", "negative", "approval", "pointer_only"):
            say(f"    mention/flag '{key}': {sum(1 for f in file_rows if f[key])}/{len(file_rows)}")
    else:
        say("CLAUDE.md sample: none read (no eligible repos or fetch failed)")
    if tr_rows:
        any_t = sum(1 for t in tr_rows if t["claude_trailer"] > 0)
        named = sum(1 for t in tr_rows if t["model_named"] > 0)
        multi = sum(1 for t in tr_rows if t["trailer_authors"] >= 2)
        say(f"Trailer sample (n={len(tr_rows)}, last <=100 commits each): any Claude trailer {any_t}, "
            f"names a model {named}, >=2 distinct trailer authors {multi}")
        if models:
            say("    most common model strings: " + "; ".join(f"{m} x{c}" for m, c in models.most_common(8)))
        say(f"    (side counts) revert-looking commits {sum(t['reverts'] for t in tr_rows)}, "
            f"fix/bug-looking commit titles {sum(t['bugfix_msgs'] for t in tr_rows)} of {sum(t['commits'] for t in tr_rows)}")
    say()
    say("N5  control pool upper bound (>=10 stars, not archived, pushed after "
        f"{a.control_pushed_after}; includes adopters): " + ", ".join(f"{k} {v}" for k, v in controls.items()))
    if extras:
        say()
        say("Extras (raw code-search total_count, unfiltered):")
        for k, v in extras.items():
            say(f"    {k}: {v}")
    say()
    say("Caveats: N2-N4 are scaled from a sample drawn from the <=1000 hits per size bucket, so they are rough.")
    say("The scan-time pilot (SonarQube on ~5 repos) is a separate manual step; this script does not run SonarQube.")
    with open(os.path.join(a.out, "summary.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines_out) + "\n")
    print(f"\nWrote summary.txt, sample_repos.csv, claude_md_sample.csv, trailer_sample.csv to {a.out}")


if __name__ == "__main__":
    main()