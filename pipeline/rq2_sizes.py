#!/usr/bin/env python3
"""
RQ2 instruction-file measures (prereg/rq2_config_size.md sections 4 and 7), from the files saved by scan_study.py in
data/interim/study_claude_files/ (the shallowest CLAUDE.md at the adoption commit, and its @ imports one level deep).

Per adopter:
  lines           lines of the combined text: the CLAUDE.md plus every import that exists (missing imports count 0)
  own_lines       lines of the CLAUDE.md alone
  pointer_only    1 if the CLAUDE.md alone has at most 5 lines and contains an @ import
  missing_import  number of @ references that point to no file at the adoption commit (flagged, counted as 0 lines)
  keyword_score   0 to 5: how many of five topics the combined text mentions (fixed word list from Feasibility.py)
  auto_generated  1 if the text has the standard opening line that Claude Code's /init writes (flagged, not excluded)
Output: data/interim/rq2_sizes.csv, with a count summary printed.
"""
import csv
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca

TOPICS = {
    "tests": ["test", "tests", "pytest", "jest", "vitest"],
    "lint": ["lint", "linting", "eslint", "prettier", "ruff", "flake8"],
    "types": ["mypy", "typecheck", "type-check"],
    "coverage": ["coverage"],
    "complexity": ["complexity"],
}
INIT_LINE = re.compile(r"this file provides guidance to claude code", re.I)


def n_lines(text):
    return len(text.splitlines()) if text else 0


def keyword_score(text):
    low = text.lower()
    return sum(any(re.search(r"(?<![a-z0-9-])" + re.escape(w) + r"(?![a-z0-9-])", low) for w in words) for words in TOPICS.values())


def main():
    files = sorted(glob.glob(os.path.join(ca.INTERIM_DIR, "study_claude_files", "*.json")))
    rows, errors = [], 0
    for path in files:
        d = json.load(open(path, encoding="utf-8"))
        if d.get("error"):
            errors += 1
            rows.append({"repo": d["repo"], "error": d["error"]})
            continue
        own = d.get("text") or ""
        imps = d.get("imports") or []
        found = [i["text"] or "" for i in imps if i.get("exists")]
        combined = "\n".join([own] + found)
        rows.append({
            "repo": d["repo"], "lines": n_lines(own) + sum(n_lines(t) for t in found), "own_lines": n_lines(own),
            "pointer_only": int(n_lines(own) <= 5 and len(imps) > 0),
            "missing_import": sum(1 for i in imps if not i.get("exists")),
            "keyword_score": keyword_score(combined), "auto_generated": int(bool(INIT_LINE.search(combined))),
            "main_path": d.get("main_path", ""), "adoption_commit": (d.get("adoption_commit") or "")[:10], "error": ""})
    out = os.path.join(ca.INTERIM_DIR, "rq2_sizes.csv")
    cols = ["repo", "lines", "own_lines", "pointer_only", "missing_import", "keyword_score", "auto_generated", "main_path", "adoption_commit", "error"]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, restval="")
        w.writeheader()
        w.writerows(rows)
    ok = [r for r in rows if not r.get("error")]
    print(f"adopter files: {len(files)}; measured: {len(ok)}; errors: {errors}")
    if ok:
        s = sorted(r["lines"] for r in ok)
        print(f"lines: median {s[len(s) // 2]}, range {s[0]} to {s[-1]}; pointer-only {sum(r['pointer_only'] for r in ok)}; "
              f"with a missing import {sum(1 for r in ok if r['missing_import'])}; /init opening line {sum(r['auto_generated'] for r in ok)}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
