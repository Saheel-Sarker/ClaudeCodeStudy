#!/usr/bin/env python3
"""
Speed-up for the matching step (S3): look up the language (and archived / fork flags) of the lookalike candidates in
batches of 100 with GitHub's GraphQL API, instead of one REST call per repository.

Same facts as match_lookalikes.GitHubFacts.facts() (language, archived, fork, exists), same GitHub data, only fetched
faster (GraphQL has its own rate limit). The method does not change. Results go to their own file,
data/raw/count/match_gh_repos_gql.json, in the same record format; merge_into_cache() copies them into
match_gh_repos.json, which the matching stage reads. Resumable: repos already in either file are skipped.

USAGE: python pipeline/prefetch_languages_gql.py            (fetch)
       python pipeline/prefetch_languages_gql.py --merge    (copy results into the matching cache; stop the match job first)
"""
import argparse
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca
import pandas as pd
import requests

SCORED = os.path.join(ca.ROOT, "data", "raw", "match", "scored.parquet")
GQL_FILE = "match_gh_repos_gql.json"
MAIN_FILE = "match_gh_repos.json"
BATCH = 100


def build_query(names):
    parts = []
    for i, full in enumerate(names):
        owner, _, repo = full.partition("/")
        parts.append(f"r{i}: repository(owner: {json.dumps(owner)}, name: {json.dumps(repo)}) "
                     f"{{ primaryLanguage {{ name }} isArchived isFork }}")
    return "query { " + " ".join(parts) + " rateLimit { remaining cost resetAt } }"


def fetch_batch(names):
    tries = 0
    while True:
        try:
            r = ca.S.post(f"{ca.API}/graphql", json={"query": build_query(names)}, timeout=90)
        except requests.RequestException as e:
            tries += 1
            if tries > 8:
                raise
            print(f"  network error ({type(e).__name__}), retrying", flush=True)
            time.sleep(10 * tries)
            continue
        if r.status_code in (502, 503, 504, 408) or (r.status_code in (403, 429) and "rate" in r.text.lower()):
            tries += 1
            if tries > 12:
                r.raise_for_status()
            wait = int(r.headers.get("Retry-After", 30 * tries))
            print(f"  GitHub said {r.status_code}, sleeping {min(wait, 300)}s", flush=True)
            time.sleep(min(wait, 300))
            continue
        r.raise_for_status()
        j = r.json()
        data = j.get("data") or {}
        if not data and j.get("errors"):
            tries += 1
            if tries > 5:
                raise RuntimeError(str(j["errors"])[:300])
            time.sleep(15 * tries)
            continue
        return data


def record(node):
    if not node:
        return {"exists": False}
    lang = (node.get("primaryLanguage") or {}).get("name")
    return {"exists": True, "language": lang, "archived": bool(node["isArchived"]), "fork": bool(node["isFork"])}


def fetch_all():
    ca.init_session()
    scored = pd.read_parquet(SCORED, columns=["repo_name", "treatment"])
    names = sorted(scored.loc[scored["treatment"] == 0, "repo_name"].unique())
    main, gql = ca.Cache(MAIN_FILE), ca.Cache(GQL_FILE)
    todo = [n for n in names if main.get(n) is None and gql.get(n) is None]
    print(f"candidates {len(names):,}; already known {len(names) - len(todo):,}; to fetch {len(todo):,} "
          f"({-(-len(todo) // BATCH)} requests)", flush=True)
    t0 = time.time()
    for k in range(0, len(todo), BATCH):
        chunk = todo[k:k + BATCH]
        data = fetch_batch(chunk)
        for i, full in enumerate(chunk):
            gql.put(full, record(data.get(f"r{i}")))
        time.sleep(0.3)
        done = k // BATCH + 1
        if done % 20 == 0:
            gql.save()
            rl = data.get("rateLimit", {})
            print(f"  {min(k + BATCH, len(todo)):,}/{len(todo):,} fetched in {(time.time() - t0) / 60:.1f} min; "
                  f"GraphQL points left {rl.get('remaining')}", flush=True)
    gql.save()
    print("done", flush=True)


def merge_into_cache():
    main, gql = ca.Cache(MAIN_FILE), ca.Cache(GQL_FILE)
    added = 0
    for k, v in gql.d.items():
        if main.get(k) is None:
            main.d[k] = v
            added += 1
    main.save()
    print(f"merged {added:,} new records into {MAIN_FILE} (now {len(main.d):,})")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--merge", action="store_true")
    a = ap.parse_args()
    merge_into_cache() if a.merge else fetch_all()
