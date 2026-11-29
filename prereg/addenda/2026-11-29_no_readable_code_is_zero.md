# Dated note 17 (2026-11-29): a scan that worked but found nothing to count is 0, not missing

Applies to the full-scan rule (dated note 7) and dated note 11 (languages). Written before any outcome exists: no
commits, lines added, warnings, complexity or duplication value has been computed or looked at for any Claude Code
repository. Seen when writing: scan statuses, blank-field counts and the projects' main languages only. Decided by the
author on 2026-11-29.

## What was found
SonarQube leaves a field blank, instead of writing 0, when it finds nothing to count:
- "lines of code" is blank when a scan worked but found no code SonarQube reads (792 of 6,740 successful scans so far;
  every one also has an empty language list). These are mostly projects whose main language SonarQube Community does
  not analyse (C++, C#, Swift, Rust, Julia and others; see dated note 11) and that have no side files it reads.
- "cognitive complexity" is blank when the code read has no functions (397 successful scans; Docker, XML, CSS and HTML
  files only).
The panel builder and the analysis script treated these blanks like failed scans, so the full-scan rule left the
projects out. That was not intended and conflicts with dated note 11, under which the main tests keep all languages,
as in He et al.

## Rule
- In a month whose scan finished without error (status `ok`, or `skipped` as the same commit as such a month), a blank
  "lines of code" is 0 and a blank "cognitive complexity" is 0. Bugs, vulnerabilities and code smells are already
  recorded as 0 in these scans.
- Duplicated-lines and comment-lines percentages stay blank when there are 0 lines of code (a share of nothing is not
  defined). Those months drop out of the duplicated-lines estimate only; they do not make the project incomplete.
- Failed, timed-out, `not_scanned` and missing months are unchanged: still missing, and the full-scan rule still
  applies to them.
- These projects stay in the main tests (dated note 11). The readable-languages check from dated note 11 leaves them
  out by language, as before.
- The report gives the number of projects kept by this note.

## Why
The scan worked; there was nothing to measure. Leaving such projects out would drop about 10 to 20% of the adopters in
each window for a reason unrelated to Claude Code, and would quietly turn the main tests into a language filter, which
dated note 11 keeps as a separate check. He et al. kept projects in languages SonarQube does not analyse (24 Rust
projects, Section 3.1) and do not say how blank fields were handled.

## Changes after commit
None.
