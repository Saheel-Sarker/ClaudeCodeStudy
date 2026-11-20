# Dated note 4 (2026-11-20): top-up sample for RQ3, and the trend check (RQ3 section 8.1)

Status: DRAFT until committed. Applies to `prereg/rq3_windows.md` (sections 6 and 8.1) and `prereg/rq1_comparison.md`.
Written before any outcome exists: no commits, lines added, warnings, complexity or duplication value has been computed
for any Claude Code repository. Seen when writing: adopter counts and adoption dates only (count pass, 800 pages:
W1 29, W2 33, W3 89, W4 93 eligible adopters), and scan timings (about 1.1 minutes per scan). The author delegated these
decisions to Claude on 2026-11-20 ("decide the stuff we need to decide"), with the right to overrule before outcomes exist.

## 1. Why
The RQ3 merge rule (section 6) needs at least 50 treated repositories per window. With 29 and 33 in W1 and W2, the
literal rule merges all three windows and reports RQ3 only as the trend check. The author wants the three windows.

## 2. Top-up sample (oversampling of W1 and W2)
- The count pass's random page draw (seed 834) is extended past 800 pages, in the same order, until W1 and W2 each have
  enough eligible adopters to reach at least 50 treated repositories after matching (target about 55 eligible each).
- Adopters found on pages 801 and later in W1 and W2 are the "top-up". They are matched and scanned with the same rules.
- The three windows are then tested as written in `prereg/rq3_windows.md` section 7. If a window still has fewer than 50
  treated repositories after matching, section 6 applies unchanged.
- **RQ1 and RQ2 use only the original sample** (eligible adopters from pages 1 to 800, saved as
  `data/interim/count_sample_files_800pages.csv`), so the pooled effect is not tilted toward early adopters.
  Reason: the top-up over-represents W1 and W2 on purpose; within each window it is still a random sample.

## 3. Extra W3 adopters found on pages 801 and later
- Scanned LAST, after the main sample and the top-up, in a random order (seed 834), and only while scanning time remains
  before the scan stop date (2026-12-05). Whatever is scanned is a random subset of them.
- Used only for RQ3 (the W3 estimate and the trend check), never for RQ1 or RQ2.
- W4 keeps its own rule (`2026-11-19_w4_budget.md`); the extras come first, so W4 is expected to be "not scanned".

## 4. Trend check (RQ3 section 8.1), specified here as that section requires
- Groups: treated repositories in date order of adoption, grouped by whole calendar months; neighbouring months are
  merged, in date order, until a group has at least 30 treated repositories. A group never crosses a window cutoff
  (2025-09-29, 2026-02-05); a group that is still under 30 at a cutoff is merged into the previous group of the same
  window (or, if it is the window's only group, kept and flagged as small).
- One static effect per group, same estimator and specification as RQ1, for static analysis warnings, cognitive
  complexity and lines added.
- A straight line is fitted through the group estimates (x = the group's median adoption date in months since
  2025-03-01), weighted by 1 / SE^2. Reported: slope per year, with a 95% interval (slope +/- 1.96 x its SE). Interval
  includes zero: "no clear trend". Descriptive only; no verdict. Reported whether or not it agrees with the windows.
- The chart shows each group's estimate with its 95% interval, the fitted line, and model release dates as vertical
  lines (the two cutoffs drawn stronger).
- This may be revised once, after the count finishes, using adoption dates only (never outcomes), if the real dates
  make a group rule unworkable; any revision is a further dated note committed before outcomes exist.

## 5. Changes after commit
Any change is a further dated note committed before the outcomes it affects exist; a change made after outcomes exist is
labelled "added after seeing results" in the report.
