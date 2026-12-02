"""Flag lookalikes whose default branch has another AI coding tool's config file (dated note 19, check only).

For each lookalike (role "control" in data/interim/study_projects.csv), read the file list at the root of its default
branch as it is today, and flag it if any of these exist (exact names, as locked in dated note 19):
    AGENTS.md, GEMINI.md, .cursorrules, .cursor/rules, .windsurfrules, .clinerules, .github/copilot-instructions.md
`.cursor/rules` and `.github/copilot-instructions.md` cost one extra call each, only when `.cursor` or `.github` exists.

Output: data/interim/lookalike_ai_tools.csv (full_name, flagged, files, status). A repository GitHub no longer serves is
status "unavailable" and not flagged; the count is logged. Resumable: answers are cached in
data/raw/count/lookalike_ai_tools.json, so a rerun makes no new calls for repositories already checked.
Run before the analysis (the flag list must exist before any outcome is computed).
"""
import csv
import os
import sys
import time
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca   # token loading, retrying GitHub GET, simple JSON cache

PROJECTS = os.path.join(ca.INTERIM_DIR, "study_projects.csv")
OUT = os.path.join(ca.INTERIM_DIR, "lookalike_ai_tools.csv")
ROOT_FILES = ("AGENTS.md", "GEMINI.md", ".cursorrules", ".windsurfrules", ".clinerules")
SUB_FILES = {".cursor": ".cursor/rules", ".github": ".github/copilot-instructions.md"}


def check(full):
    r = ca.get(f"{ca.API}/repos/{full}/contents/")
    time.sleep(ca.SLEEP_CORE)
    if r is None:
        return {"status": "unavailable", "files": []}
    names = {e["name"] for e in r.json()} if isinstance(r.json(), list) else set()
    found = [n for n in ROOT_FILES if n in names]
    for folder, path in SUB_FILES.items():
        if folder in names:
            s = ca.get(f"{ca.API}/repos/{full}/contents/{path}")
            time.sleep(ca.SLEEP_CORE)
            if s is not None:
                found.append(path)
    return {"status": "ok", "files": found,
            "checked_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")}


def main():
    ca.init_session()
    cache = ca.Cache("lookalike_ai_tools.json")
    with open(PROJECTS, newline="", encoding="utf-8") as f:
        ctrls = sorted({r["full_name"] for r in csv.DictReader(f) if r["role"] == "control"})
    print(f"lookalikes to check: {len(ctrls)}; already in cache: {sum(cache.get(c) is not None for c in ctrls)}")
    for i, full in enumerate(ctrls, 1):
        if cache.get(full) is None:
            cache.put(full, check(full))
        if i % 100 == 0:
            print(f"  {i} of {len(ctrls)}", flush=True)
    cache.save()
    rows = [{"full_name": c, "flagged": int(bool(cache.get(c)["files"])), "files": ";".join(cache.get(c)["files"]),
             "status": cache.get(c)["status"]} for c in ctrls]
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["full_name", "flagged", "files", "status"])
        w.writeheader()
        w.writerows(rows)
    n_flag = sum(r["flagged"] for r in rows)
    n_gone = sum(r["status"] == "unavailable" for r in rows)
    print(f"checked {len(rows)}; flagged {n_flag}; unavailable (not flagged) {n_gone}")
    for name in ROOT_FILES + tuple(SUB_FILES.values()):
        print(f"  {name}: {sum(name in r['files'].split(';') for r in rows)}")
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
