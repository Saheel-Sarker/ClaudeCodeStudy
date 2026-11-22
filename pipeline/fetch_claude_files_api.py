#!/usr/bin/env python3
"""
Fetch every main-sample adopter's instruction files from the GitHub API, without cloning, in the same shape and with the
same definitions as scan_study.save_adopter_files(): adoption commit = the oldest commit on the default branch touching the
sampled CLAUDE.md; text = the repository's shallowest CLAUDE.md at that commit; imports = its @ references, one level deep.
Used to start the RQ2 hand check (step R2.3) before the scanner reaches every adopter. Writes only files that do not
exist yet in data/interim/study_claude_files/ (the scanner's own copies are kept), without the trailer list (scanner only).
"""
import csv
import glob
import json
import os
import re
import sys
import time
from urllib.parse import quote

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import count_adopters as ca
from scan_study import IMPORT_RE, CLAUDE_DIR


def oldest_commit(full, path):
    url = f"{ca.API}/repos/{full}/commits"
    r = ca.get(url, path=path, per_page=100)
    if r is None or not r.json():
        return None
    last = r.links.get("last", {}).get("url")
    if last:
        r = ca.get(last)
    j = r.json()
    c = j[-1]
    return c["sha"], c["commit"]["author"]["date"]


def file_at(full, sha, path):
    r = ca.get(f"{ca.API}/repos/{full}/contents/{quote(path)}", ref=sha)
    if r is None:
        return None
    j = r.json()
    if isinstance(j, dict) and j.get("encoding") == "base64":
        import base64
        return base64.b64decode(j["content"]).decode("utf-8", errors="replace")
    return None


def main():
    ca.init_session()
    if "--all" in sys.argv:
        # every adopter in the study list (main, top-up, W3 extras), with its sampled path from any count pass file
        paths = {}
        for f in sorted(glob.glob(os.path.join(ca.INTERIM_DIR, "count_sample_files*.csv"))):
            for r in csv.DictReader(open(f, encoding="utf-8")):
                paths.setdefault(r["full_name"], r["path"])
        ads = [r["full_name"] for r in csv.DictReader(open(os.path.join(ca.INTERIM_DIR, "study_projects.csv"), encoding="utf-8"))
               if r["role"] == "adopter"]
        missing = [a for a in ads if a not in paths]
        if missing:
            print(f"no sampled path for {len(missing)} adopters (left out): {missing[:5]}")
        main_set = [{"full_name": a, "path": paths[a]} for a in ads if a in paths]
    else:
        main_set = [r for r in csv.DictReader(open(os.path.join(ca.INTERIM_DIR, "count_sample_files_800pages.csv"), encoding="utf-8"))
                    if r.get("eligible") == "1" and r.get("window") in ("W1", "W2", "W3")]
    seen, todo = set(), []
    for r in main_set:
        if r["full_name"] not in seen:
            seen.add(r["full_name"])
            todo.append(r)
    os.makedirs(CLAUDE_DIR, exist_ok=True)
    made = skipped = failed = 0
    for r in todo:
        full, sampled = r["full_name"], r["path"]
        out = os.path.join(CLAUDE_DIR, full.replace("/", "__") + ".json")
        if os.path.exists(out):
            skipped += 1
            continue
        rec = {"repo": full, "sampled_path": sampled, "source": "github_api"}
        try:
            oc = oldest_commit(full, sampled)
            if not oc:
                rec["error"] = "sampled CLAUDE.md not found on the default branch"
            else:
                sha, adate = oc
                tr = ca.get(f"{ca.API}/repos/{full}/git/trees/{sha}", recursive=1)
                tree = [t["path"] for t in tr.json().get("tree", [])] if tr else []
                cands = sorted([t for t in tree if t.split("/")[-1] == "CLAUDE.md"], key=lambda t: (t.count("/"), t))
                main_p = cands[0] if cands else sampled
                text = file_at(full, sha, main_p) or ""
                base = os.path.dirname(main_p)
                imports = []
                for ref in dict.fromkeys(IMPORT_RE.findall(text)):
                    rel = ref[2:] if ref.startswith("~/") else ref
                    target = os.path.normpath(os.path.join(base, rel)).replace("\\", "/") if not ref.startswith("~") else None
                    t = file_at(full, sha, target) if target and not target.startswith("..") else None
                    imports.append({"ref": ref, "path": target, "exists": t is not None, "text": t})
                rec.update({"adoption_commit": sha, "adoption_date": adate, "claude_md_paths": cands, "main_path": main_p,
                            "text": text, "imports": imports, "tree_truncated": bool(tr and tr.json().get("truncated"))})
            made += 1
        except Exception as e:
            failed += 1
            print(f"  {full}: {str(e)[:100]}", flush=True)
            continue
        with open(out, "w", encoding="utf-8") as f:
            json.dump(rec, f)
        time.sleep(ca.SLEEP_CORE)
    who = "all study adopters" if "--all" in sys.argv else "main-sample adopters"
    print(f"{who}: {len(todo)}; fetched {made}; already saved {skipped}; failed {failed}")


if __name__ == "__main__":
    main()
