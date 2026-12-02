# Dated note 20 (2026-12-01): W3 extras cutoff moved to 2026-12-02 06:00 after a network outage

Applies to dated note 6 (`2026-11-21_w3_extras_cutoff.md`). Written before any outcome exists: no commits, lines added,
warnings, complexity or duplication value has been computed or looked at for any Claude Code repository. Seen when
writing: scan statuses and counts only. Decided by the author on 2026-12-01.

## What happened
The scanning computer lost its internet connection at about 15:00 local time on 2026-12-01. Every clone after that
failed with "Could not resolve host: github.com" (463 projects), so the scanner went through the rest of the list in
minutes and exited at 18:08 as if it were finished. It was restarted at 20:44. About 5 hours 45 minutes of scanning
were lost, and 75 of the 127 W3 extra adopters had not been scanned.

## Rule
- The W3 extras cutoff is 2026-12-02 06:00 local time (was 2026-12-02 00:00), giving back about the hours lost.
- Everything else in dated note 6 is unchanged: same order (random, seed 834), and an extra adopter is used only if it
  and its lookalikes are scanned in full by the cutoff.
- A clone that fails because GitHub cannot be reached is a network failure, not a project failure: the scanner waits
  and tries again instead of moving on. A clone that GitHub refuses (for example "Repository not found") is still a
  project failure.

## Why
The outage has nothing to do with the projects or their outcomes, and the extras scanned are still a random subset
(the scan order was fixed in advance). Giving back the lost hours restores what dated note 6 intended. The analysis
starts six hours later, which the Dec 14 deadline allows.

## Changes after commit
None.
