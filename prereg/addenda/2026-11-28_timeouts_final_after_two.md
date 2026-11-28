# Dated note 16 (2026-11-28): a month that times out twice at the 90-minute limit is final

Applies to dated note 4 (deferred slow projects) and the scanner's retry rule. Written before any outcome exists: no
commits, lines added, warnings, complexity or duplication value has been computed for any Claude Code repository. Seen
when writing: scan statuses and times only. Decided by the author on 2026-11-28, after a code review found that such
months were tried again at every restart.

## The rule
- A month that times out in the normal pass (30-minute limit) is deferred and tried again in the deferred pass with a
  90-minute limit, as before.
- A month whose scan times out twice at the 90-minute limit is final: it is not tried again, the same as a month that
  failed twice. Its project then lacks that month, so under the full-scan rule the project is left out of the analysis.
- The report gives the number of such months and projects.

## Why
A scan that runs past three times the normal limit twice is very unlikely to finish on a further try: the project is
too large for one laptop's SonarQube. Before this note each restart spent up to 90 minutes per such month, taken from the
optional W3 extras (dated note 6). The rule matches the existing "two tries" rule for failures and caps the cost.

## Changes after commit
None.
