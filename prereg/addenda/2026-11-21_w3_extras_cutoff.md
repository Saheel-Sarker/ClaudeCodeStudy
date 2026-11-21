# Dated note 6 (2026-11-21): stop scanning the W3 extras on 2026-12-01

Status: DRAFT until committed. Applies to dated note 4 (`2026-11-20_sample_topup_and_trend.md`, section 3). Written
before any outcome exists: no commits, lines added, warnings, complexity or duplication value has been computed for any
Claude Code repository. Seen when writing: counts only (main sample 151; top-up gives W1 63 and W2 75 adopters with
lookalikes; 127 extra W3 adopters, 498 projects with their lookalikes) and scan speed. Decided by the author on 2026-11-21.

## The rule
- Scanning order is unchanged: main sample and top-up, then their deferred slow projects, then the W3 extras (random
  order, seed 834), then the extras' deferred projects.
- The W3 extras are scanned only until 2026-12-01 23:59 local time (was: until the scan stop date, 2026-12-05). An extra
  adopter is used only if it and its lookalikes are scanned in full by then; the ones scanned form a random subset.
- Main-sample and top-up projects are not affected by this cutoff; they keep the 2026-12-05 stop date.

## Why
At the measured pace the extras would end about Dec 3-4, leaving RQ3's final results about ten days before the report
deadline (Dec 14). The extras add precision to the W3 estimate and the trend check but little to the W3 vs W1 comparison,
which W1 (the smallest window) limits. A Dec 1 cutoff keeps part of that gain and protects the writing time.

## Changes after commit
Any change is a further dated note committed before the outcomes it affects exist.
