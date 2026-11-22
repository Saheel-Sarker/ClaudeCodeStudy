#!/usr/bin/env python3
"""
Decide, without any judgement, whether the report session has work to do.

Compares the entries in writing/changes_for_report.md (headings "## C-NNN ...", written by the design session) with the
cursor in report/sync_state.md (line "Last entry handled: C-NNN", written by the report session).

Prints exactly one of:
  NOTHING NEW (last handled C-NNN)        exit code 0
  NEW: C-007, C-008                       exit code 1
  ERROR: <what is wrong>                  exit code 2
Reads only; never writes anything.

  python writing/check_sync.py
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG = os.path.join(ROOT, "writing", "changes_for_report.md")
STATE = os.path.join(ROOT, "report", "sync_state.md")


def main():
    try:
        log = open(LOG, encoding="utf-8").read()
        state = open(STATE, encoding="utf-8").read()
    except OSError as e:
        print(f"ERROR: {e}")
        return 2
    entries = [int(n) for n in re.findall(r"^## C-(\d{3})\b", log, re.M)]
    m = re.search(r"Last entry handled:\s*C-(\d{3})", state)
    if not entries:
        print("ERROR: no entries found in the change log")
        return 2
    if not m:
        print("ERROR: no 'Last entry handled: C-NNN' line in report/sync_state.md")
        return 2
    last = int(m.group(1))
    new = [n for n in entries if n > last]
    if not new:
        print(f"NOTHING NEW (last handled C-{last:03d})")
        return 0
    print("NEW: " + ", ".join(f"C-{n:03d}" for n in new))
    return 1


if __name__ == "__main__":
    sys.exit(main())
