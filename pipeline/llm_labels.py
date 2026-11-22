#!/usr/bin/env python3
"""
RQ2 side test (dated note 10): an LLM rates every adopter's instruction text with llm_rating/rubric.md (rubric v1).

  make   collect each adopter's CLAUDE.md plus the files it imports (the same combined text as instruction size, at the
         adoption commit, from data/interim/study_claude_files/), skip adopters already in a batch, and write new
         batches of at most 50 to data/llm_labels/batch_NNN.json (format of llm_rating/files.json).
  join   read every data/llm_labels/batch_NNN_ratings.json, check that each batch item got exactly one valid rating,
         and write data/interim/rq2_llm_labels.csv (repo, rating), which pipeline/r/run_analysis.R reads.

Batches and ratings live in data/llm_labels/ (tracked in git: LLM ratings cannot be regenerated exactly).
Each batch is rated by a fresh rater that sees only the rubric and its batch file, never human ratings.

  C:/scan-data/venv-matching/Scripts/python.exe pipeline/llm_labels.py make
  C:/scan-data/venv-matching/Scripts/python.exe pipeline/llm_labels.py join
"""
import csv
import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, "data", "interim", "study_claude_files")
DIR = os.path.join(ROOT, "data", "llm_labels")
OUT = os.path.join(ROOT, "data", "interim", "rq2_llm_labels.csv")
BATCH = 50
VALID = {"yes": "Yes", "partly": "Partly", "no": "No"}


def batch_files():
    return sorted(f for f in glob.glob(os.path.join(DIR, "batch_*.json")) if not f.endswith("_ratings.json"))


def make():
    os.makedirs(DIR, exist_ok=True)
    done = set()
    for f in batch_files():
        done |= {it["repo"] for it in json.load(open(f, encoding="utf-8"))}
    items, skipped_err, skipped_done = [], 0, 0
    for path in sorted(glob.glob(os.path.join(SRC, "*.json"))):
        d = json.load(open(path, encoding="utf-8"))
        if d["repo"] in done:
            skipped_done += 1
            continue
        if d.get("error") or not d.get("text"):
            skipped_err += 1
            continue
        parts = [{"path": d.get("main_path", "CLAUDE.md"), "text": d["text"]}]
        parts += [{"path": i["path"], "text": i["text"]} for i in d.get("imports") or [] if i.get("exists") and i.get("text")]
        items.append({"repo": d["repo"], "parts": parts})
    n0 = len(batch_files())
    k = 0
    for start in range(0, len(items), BATCH):
        k += 1
        chunk = items[start:start + BATCH]
        num = n0 + k
        for j, it in enumerate(chunk, 1):
            it["id"] = f"B{num:03d}-{j:02d}"
        chunk = [{"id": it["id"], "repo": it["repo"], "parts": it["parts"]} for it in chunk]
        json.dump(chunk, open(os.path.join(DIR, f"batch_{num:03d}.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"batch_{num:03d}.json: {len(chunk)} items")
    print(f"adopter files: {len(items) + skipped_done + skipped_err}; already batched {skipped_done}; "
          f"unreadable or empty {skipped_err}; new items {len(items)} in {k} new batch(es)")


def join():
    rows, problems = [], []
    for f in batch_files():
        items = json.load(open(f, encoding="utf-8"))
        rf = f.replace(".json", "_ratings.json")
        if not os.path.exists(rf):
            problems.append(f"{os.path.basename(f)}: no ratings file yet")
            continue
        ratings = json.load(open(rf, encoding="utf-8"))
        by_id = {}
        for r in ratings:
            by_id.setdefault(r.get("id"), []).append(r)
        for it in items:
            got = by_id.get(it["id"], [])
            if len(got) != 1:
                problems.append(f"{it['id']} ({it['repo']}): {len(got)} ratings")
                continue
            r = got[0]
            rating = VALID.get(str(r.get("rating", "")).strip().lower())
            if r.get("repo") != it["repo"] or rating is None:
                problems.append(f"{it['id']}: repo or rating not valid ({r.get('repo')}, {r.get('rating')})")
                continue
            rows.append({"repo": it["repo"], "rating": rating, "batch": os.path.basename(f)[:-5], "id": it["id"]})
        extra = set(by_id) - {it["id"] for it in items}
        if extra:
            problems.append(f"{os.path.basename(rf)}: ids not in the batch: {sorted(extra)[:5]}")
    with open(OUT, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["repo", "rating", "batch", "id"])
        w.writeheader()
        w.writerows(rows)
    counts = {v: sum(r["rating"] == v for r in rows) for v in VALID.values()}
    print(f"wrote {len(rows)} labels to {OUT}: {counts}")
    for p in problems:
        print("PROBLEM:", p)
    if problems:
        sys.exit(1)


if __name__ == "__main__":
    {"make": make, "join": join}[sys.argv[1] if len(sys.argv) > 1 else "make"]()
