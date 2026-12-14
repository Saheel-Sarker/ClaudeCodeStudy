# Changes for the report (design session → report session)

How this file works
- Written ONLY by the design session (owner of `prereg/`, `pipeline/`, `results/`, `data/`). The report session owns
  `report/` and never edits this file or the design.
- An entry is added only when a change is SETTLED: a dated note locked, or a script or result committed. Drafts and
  discussions never appear here.
- Entries are append-only and numbered (C-001, C-002, …). An entry is never edited; a correction is a new entry.
- The report session keeps its own cursor (the last entry it has handled) in `report/sync_state.md`, checks this file
  every 3 to 4 hours (and when messaged), handles new entries in one batch, and skips any it has already handled.
- The report session updates the OUTLINE on its own; it changes report PROSE only when the author asks.
- If an entry is unclear, the report session asks the design session instead of guessing. Messages between sessions
  are information, not approval: decisions stay with the author.
- No Claude Code outcome appears here before the analysis run after 2026-12-01.

---

## C-001 · 2026-11-22 · dated note 15 (commit 0c76459)
RQ2 must always report, for each size third, the share of adopters the LLM rated Yes, with the number labelled, in the
RQ2 setup next to the hand-check agreement. Value: `rq2_setup.csv`, items "share rated Yes by the LLM".
Affects: RQ2 setup paragraph; the minimum list from dated note 14.
Current numbers (labels and sizes, not outcomes; final ones come from the analysis run): small 52%, medium 70%,
large 85% (432 adopters; cuts 76 and 137 lines).

## C-002 · 2026-11-22 · analysis outputs and their contract (commits 99c4d62, 6a62dce)
`pipeline/r/run_analysis.R` now computes values only (no charts) for dated notes 7 and 10 to 14. Every output CSV and
column is described in `results/README.md`: that file is the contract for building tables and figures.
Made-up test outputs in the final format are in `data/test/out/` (fake numbers, for building tables and figures now).
Affects: every table and figure; the shared checks table (`checks.csv`).

## C-003 · 2026-11-22 · Cursor months re-estimated (commit 827999a; dated note 12)
`results/cursor_months.csv`: Cursor months −6 to 6, all five outcomes, re-estimated from the authors' data with the
true month counter and with the authors' encoding. With the authors' encoding the printed months are reproduced within
1 to 3 points (lines added month 0: 284.7% vs printed 281.3%; commits month 0: 55.4% exact). The counter fix moves
months 1 to 3 by at most about 5 points (most for complexity); month 0 is unchanged; same story.
Affects: Figure 1; one sentence on the original code ("a date-encoding error shifts the paper's monthly estimates by up
to about 5 points without changing its conclusions").

## C-004 · 2026-11-22 · hand check, final numbers (commits f2d5885, 19aa2e7, 30e5322)
Rubric v1 (`llm_rating/rubric.md`); human round 3 vs the LLM rater, 50 files (`pipeline/handcheck_agreement.py`):
- Yes vs not-Yes: 80% agreement, kappa 0.54 (95% range 0.29 to 0.77); agreement on Yes files 85%, on not-Yes 69%.
- Three categories: 72%, kappa 0.43 (range 0.20 to 0.63); weighted kappa 0.49.
- Size vs rating (Spearman): size 0.47, keyword score 0.40.
- Yes rate by size, human: median split 76% vs 52%; thirds 41% / 65% / 88% (cuts 61 and 134 lines on these 50 files).
- Rubric v2 was drafted and withdrawn the same day (commits 0688abb, bdedb3f); never used.
- Known rubric gaps for the limits: project-specific rules and templates, documentation-only repositories, process rules.
Affects: RQ2 setup sentence; appendix (full hand-check numbers); limits.

## C-005 · 2026-11-22 · LLM labels for the RQ2 side test, done (commits 8770dfa, 2b9b29a)
All 432 study adopters labelled with rubric v1 by fresh helper agents (`pipeline/llm_labels.py`, `data/llm_labels/`):
298 Yes, 78 Partly, 56 No, so the side test is 298 Yes vs 134 not-Yes (both above 50).
- On the 50 hand-check files, the production labels agree with the human 80% (Yes vs not-Yes) and with the earlier LLM
  rater 92% (consistency).
- Spot check of 10 new files by the author: 7 to 8 of 10 matched.
- One batch was redone because its rater skimmed instead of reading in full; skimming changed 5 of 50 labels.
- Late adopters (added after 2026-11-22) get a final mini round before the cutoff.
Affects: RQ2 setup; methods (how the side test was labelled); the checks table row "LLM label".

## C-006 · 2026-11-22 · Windows file names (finding for the limits)
On Windows, files whose names Windows does not allow (for example with ":") are left out of the scan. This affected
5 projects; in all but one fewer than 1% of files. The exception, `100mslive/100ms-docs`, lost 4,140 of 10,280 files,
all generated documentation (HTML, JSON), and mostly timed out anyway.
Affects: limits (single-laptop, Windows-only environment; same point as the VM pilot).

## C-007 · 2026-11-22 · report layout decisions the author made in the design session
Decided by the author in conversation (not dated notes; layout only, so they do not change what must be reported under
dated note 14). Values for each come from the CSVs in `results/README.md`.
1. Figure 1 (RQ1): five small graphs, one per outcome, in two rows (speed on top: commits, lines added; quality below:
   warnings, complexity, duplicated lines). Each graph: Claude Code and Cursor (re-estimated, `study = cursor_reestimated`)
   as two lines over months 0 to 3, with shaded 95% bands; months -6 to -1 shown faintly on the left (pre-trend view).
   The paper's printed points (`cursor_printed`) may be marked. The author said: "plan for 5, trim later if necessary"
   (commits and duplicated lines can move to an appendix if space is tight).
2. Table 1 (RQ1): five outcome rows; columns Cursor (paper), Claude Code (ours), gap ("differs" / "cannot be told
   apart"), pattern holds? (verdict for lines added, warnings, complexity only). A note under it: the two studies
   average different follow-up lengths; Figure 1 is the like-for-like view.
3. Figure 2 (RQ2): three small dot-and-whisker graphs (warnings, complexity, golf total), each with small, medium and
   large as dots with 95% bars, same y-axis across graphs; lower is better.
4. RQ2 setup: an optional box plot of instruction-file sizes per size group.
5. Wording for a mixed result: say "mixed" (not "a tie"), and use the golf total to say which way it leans
   (e.g. "mixed: warnings much lower, complexity slightly higher; golf total lower for large files").
6. RQ3 figure: the same style as Figure 2, with W1, W2, W3 in place of small, medium, large.
Affects: the outline's table and figure plan for RQ1, RQ2 and RQ3.

## C-008 · 2026-11-27 · changes from the proposal, table updated; professor's replies
`writing/proposal_to_report_notes.md` (section "Must be updated or explained") is updated to the current design. Changed
rows: sample (432 W1-W3 adopters, three lookalikes each, 1,698 projects; W3 extras cut at the Dec 1 cutoff; dated notes
4, 6, 7, 8), RQ2 (size thirds with golf total; median split and LLM label as checks; dated notes 10, 15), languages
(readable-languages check, dated note 11), RQ3 (91 / 125 / 216 adopters, all above the merge threshold of 50; W4 not
scanned), and a new row for Figure 1's re-estimated Cursor months (dated note 12).
The professor replied to the slides (2026-11-27): 281% vs 284.7% for lines added in month 0 is "close enough"; and asked
whether eligibility was computed per window and suggested looser filters or a lower merge threshold to grow RQ3. The
author answers that eligibility is checked against each repository's own adoption date and that all windows already
exceed 50, so filters and threshold stay as written.
Affects: section 4.4 "Changes from the proposal" (the table); optionally one sentence in RQ1 that the professor accepted
the reproduction gap; RQ3 setup (adopters per window, final numbers from the analysis run).

## C-009 · 2026-11-28 · dated note 16: two 90-minute timeouts make a month final
`prereg/addenda/2026-11-28_timeouts_final_after_two.md`. A month that times out twice at the deferred 90-minute limit is
not tried again (like a month that failed twice); its project then lacks that month and is left out under the
full-scan rule. Scanner code: `pipeline/scan_study.py` (`_timed_out`).
Affects: methods (scanning and retries, one sentence: "every month got two tries; a month that could not be scanned
within 90 minutes twice is reported missing"); limits (the largest projects are the ones most likely lost); the sample
log should give the number of such months and projects (final count after the scans).

## C-010 · 2026-11-28 · scanner stops spending time on projects already left out
Decided by the author: once a project has a month that will never be scanned (failed twice, or two 90-minute timeouts
under dated note 16), its remaining months are not scanned. They are recorded with status `not_scanned` and the note
"project already incomplete", and count as missing in `build_panel.py`. This changes no analysed number: under the
full-scan rule such a project is left out anyway. First case: `PostHog/posthog-foss` (months 202604 to 202606 failed
twice; the JavaScript analyser crashes on its 2.3 million lines).
Affects: the sample log and limits (count projects left out because of unscannable months, with `not_scanned` months
counted in that group, not as a separate loss).

## C-011 · 2026-11-28 · full-scan rule is stricter than the original (one sentence, if space allows)
He et al. describe their data as "an unbalanced panel, as not all repositories have observations over the entire
observation period" (Section 3.2, paper PDF). They do not say whether failed or timed-out scans were dropped or kept.
This study leaves out any project with a month that could not be scanned (full-scan rule, dated note 7; dated note 16;
C-010); months before a repository's first commit are dropped, as in an unbalanced panel.
Suggested sentence (changes table or methods): "I leave out any project with a month that could not be scanned; the
original study keeps an unbalanced panel and does not report how failed scans were handled."
Affects: section 4.4 "Changes from the proposal" or the methods, at the author's discretion (page limit).

## C-012 · 2026-11-29 · dated note 17: a scan that found nothing to count is 0, not missing
`prereg/addenda/2026-11-29_no_readable_code_is_zero.md`. SonarQube leaves "lines of code" blank when a scan works but
finds no code it reads (mostly projects in languages it does not analyse, dated note 11), and leaves complexity blank
when the code read has no functions (Docker, XML, CSS). These blanks were treated as failed scans, so the full-scan
rule dropped the projects. Now they are 0; the duplicated and comment percentages stay blank at 0 lines. Code:
`pipeline/build_panel.py`. The projects stay in the main tests; the readable-languages check leaves them out by language.
Affects: methods (one sentence: "a scan that ran but found nothing to count is recorded as 0, not as missing"); the
sample log (number of projects kept by this rule, final count after the scans).

## C-013 · 2026-11-30 · RQ2 quality rating: the method in one place (documentation only, no rule change)
Written out so the RQ2 methods can be drafted from this file alone. Sources: `llm_rating/rubric.md` (rubric v1),
`prereg/rq2_config_size.md` section 7 item 4, `prereg/addenda/2026-11-22_rq2_thirds_and_llm_label.md`; numbers in C-004
and C-005.
- What is rated: one question per instruction file (the CLAUDE.md plus any files it imports with `@`, read together):
  does it give the AI quality instructions?
  - Yes: at least one clear rule about code quality, e.g. run tests, lint or type checks before finishing, or the
    project's coding conventions to follow ("follow pattern X", "reuse helper Y"). One clear rule is enough.
  - Partly: thin or vague guidance ("write clean code"), check commands listed without saying to use them, tools only
    named ("we use Jest"), or only a restriction ("never run formatting commands").
  - No: only a project description, setup or build commands, architecture, or a pointer to another file.
- Where the rules came from: settled from the author's second round of hand ratings, then frozen as rubric v1. A v2
  was drafted and withdrawn the same day, never used (C-004).
- Hand check: 50 files chosen at random, including some pointer-only files. The author rated them (round 3) and an
  LLM rated them with the same rubric, each without seeing the other's ratings.
- All adopters: every one of the 432 adopters' files was rated with rubric v1 by Claude Opus 5.5 in fresh Claude Code
  sessions, about 50 files per batch, with no outcome data and no human ratings in the session. A script split the
  batches, checked every file got exactly one rating, and joined them. The 50 hand-check files were rated again in
  these batches, so all labels come from one procedure. Done before any outcome was estimated.
- Use: Yes vs not-Yes (Partly and No together) is a check next to the main RQ2 test, which splits by instruction size.
Suggested sentence: "The author and an LLM (Claude Opus 5.5) independently rated 50 randomly chosen files with a fixed
rubric (does the file give quality instructions: Yes, Partly or No) and agreed on 80% of Yes vs not-Yes decisions;
the LLM then rated all 432 adopters the same way."
Affects: RQ2 methods; appendix (full rubric could be quoted from `llm_rating/rubric.md`).

## C-014 · 2026-12-01 · Two adopters left out: no GH Archive covariates (dated note 18)
gpsaggese/helpers (W1) and u-gems/u-attributes (W3) have no GH Archive events under their names since 2024-01
(likely an earlier rename), so they have no covariates and are left out of the panel and every test. Their
lookalikes stay. Locked before any outcome was seen. He et al. do not say how they handled this case.
Suggested sentence: "Two adopters with no GH Archive activity under their current names were excluded, since the
model's covariates could not be computed for them (one each in W1 and W3)."
Affects: sample counts in the methods; limitations (one line).

## C-015 · 2026-12-01 · Lookalike exclusion: what was actually done, plus a check (dated note 19)
Lookalikes were excluded only if they ever had a CLAUDE.md, matching the paper's "never adopted Cursor" rule. The
proposal's extra filter (other agent config files, Claude commit trailers) was not applied. Lookalikes may therefore
use other AI tools, which would make the measured effect smaller rather than larger. As in He et al. (who kept such
repositories and checked subsets), the main RQ1 tests are re-run without lookalikes whose default branch has another
AI tool's config file (AGENTS.md, .cursorrules, Copilot instructions and similar; list in dated note 19). Both results
are reported; the main one uses every lookalike.
Suggested sentence: "As in He et al., lookalikes were excluded only if they had ever used the studied tool; a check
without lookalikes showing other AI coding tools' config files is reported alongside."
Affects: methods (lookalike selection), results (check), limitations (tools removed before the check are missed).
Correction (same day): He et al.'s check is in Section 4.3 (Figure 4, row 3) and splits the adopters (Cursor plus other
tools vs Cursor only), finding the other tools weaken the effect only slightly. Ours checks the lookalikes instead;
the report should say both ask the same question from different sides.

## C-016 · 2026-12-01 · W3 extras cutoff moved to Dec 2 06:00 after a network outage (dated note 20)
The scanning computer lost its internet connection from about 15:00 to 20:44 on Dec 1; every clone failed and the
scanner exited early. The cutoff moves from Dec 2 00:00 to 06:00 to give back the lost hours. Order and the
full-scan rule are unchanged, so the extras scanned remain a random subset. The scanner now waits out a lost
connection instead of skipping projects. The analysis starts about six hours later.
Suggested sentence: not needed in the report beyond the final count of W3 extras scanned (see the later count entry);
mention only if the timeline is described.
Affects: W3 sample count; timeline.

## C-017 · 2026-12-02 · Final sample, before the analysis run
Scans ended 2026-12-02 06:02 (cutoff, dated note 20). Counted with the analysis rule (adopter and at least one
lookalike scanned in full), before any outcome was computed:
- Adopters used: W1 89, W2 122, W3 143 (354 in all). W3 = 87 of 89 main-sample + 56 of 126 W3 extras.
- Not used (76): W3 extras never reached before the cutoff 69; a failed or timed-out month 5 (W1 1, W2 2, W3 2);
  no lookalike scanned in full 1 (W3, plus any in W2: W2 has 123 fully scanned, 122 used); no covariates 2 (dated note 18,
  counted before the panel).
- Lookalikes: 343 adopters have all 3 scanned in full, 11 have 2, none has only 1.
- Dated note 19 flags: 110 of 1,266 lookalikes have another AI tool's config file (AGENTS.md 87, Copilot instructions
  14, .cursor/rules 12, .cursorrules 3, .clinerules 2, GEMINI.md 1); 1 no longer on GitHub (not flagged). The analysis
  log gives the number among lookalikes used.
- No fully scanned project lacks git stats or covariates (checked against the zero-filling in build_panel.py).
Affects: methods (sample), results tables (n), limitations (W3 extras partly scanned, random order seed 834).

## C-018 · 2026-12-02 · The analysis run (once, as locked)
`pipeline/run_all_analysis.py` ran on 2026-12-02 13:13 on the final sample (C-017). Results: `results/analysis/summary.md`
and CSVs (see `results/README.md`). Headlines for the outline (verdict words exactly as the rules define them):
- RQ1: warnings +24.7% and complexity +52.6%, both "holds" (persist at months 2 and 3); similar to Cursor (cannot be
  told apart). Lines added +139% and commits +32%, both clearly higher than Cursor; velocity verdict "does not hold"
  because the lines-added gain does NOT fade by months 2-3 (Cursor's did). Lines-added pre-trend: 2 of 5 early months
  exclude zero (a caution to report).
- RQ2: not supported (not clear); larger files are not linked to smaller quality costs.
- RQ3: W3 vs W1 leans against (not clear); W2 has the largest effects. No clear trend over adoption month.
- Checks (original sample, readable languages, without lookalikes using other AI tools, median split, LLM label) give
  the same RQ1 quality verdicts; the AI-tools check flagged 88 lookalikes used and dropped 4 adopters.
Affects: results and discussion sections.

## C-019 · 2026-12-02 · RQ3 trailer table fixed after the analysis run (description only; no verdict affected)
Found after the run: only 20 of 432 adopter files held the first-4-months commit list (RQ2's API fetch created most
files without it, and the scanner skips files that exist), so the trailer table showed W1 from 20 projects and W2/W3
as 0. pipeline/fetch_trailers_api.py filled the lists from the GitHub API with the scanner's own date window (matched
the scanner exactly on 5 projects tested, up to 2,678 commits); rq3_trailers.py now also reports how many adopters
have a list. Only the trailer table was re-run. 1 adopter (SetuHQ/docs) is no longer on GitHub.
New table (commits in the first 4 months after adoption with a Claude Co-Authored-By trailer):
- W1: 7.9% of 19,934 commits (91 adopters); no model named in any trailer (older Claude Code wrote no model name).
- W2: 13.7% of 51,234 (125); most named: Opus 4.6 4,298, Opus 4.5 1,169, Opus 4.7 396, Sonnet 4.6 392, Sonnet 4.5 212.
- W3: 14.0% of 55,775 (215); most named: Opus 4.8 2,040, Fable 5 1,490, Opus 4.7 1,377, Opus 4.6 1,184, Opus 5 762.
For the limitations (ruleset s10 already names this): follow-up straddles later releases. W2 adopters' most-named
model is Opus 4.6, a W3-era model, and W3 adopters already used Claude 5 models within 4 months, so windows mark when a
project adopted, not which model it used.
Affects: RQ3 results (trailer table), limitations.

## C-020 · 2026-12-02 · Two details for the results and limits (from results already in C-018; nothing re-run)
1. Correction to C-018: not every check matched the main verdict. In RQ2 the LLM-label check (files the LLM rated "Yes"
   vs the rest) came out "supported (not clear)", while the main size test and the other checks say "not supported
   (not clear)". Both are "not clear", so neither is a finding; the report should state the check as it came out.
2. Months before adoption, RQ1 (rq1_dynamic.csv). Lines added dipped before adoption: -37% at month -4 and -24% at
   month -3 (both clearly below zero), back near zero by month -2. Part of the jump at adoption may be a rebound from
   a quiet spell, so the +139% is likely an overestimate. Warnings rose slowly toward adoption (-11% at month -6 to
   -1% at month -2; only month -6 clearly below zero), so part of the +24.7% may be a trend already under way.
   Commits and complexity show no such pattern.
Affects: RQ2 checks table, RQ1 results (caution), limitations.

## C-021 · 2026-12-02 · Matching quality for the final sample (replaces the 243-adopter figures in the methods)
pipeline/match_summary_final.py (reads only) recomputes balance for the 354 adopters and 1,032 lookalikes the analysis
used, with the same formulas as pipeline/match_lookalikes.py. Output: results/match_summary_final.txt and
results/match_balance_final.csv. The old results/match_summary.txt (243 adopters offered) stays as the record of the
matching step itself.
- Scoring model AUC 0.615 (paper 0.83-0.91). The model was fitted once on all 823 adopters and 180,000 candidates and
  is not refitted; 0.59 in older notes was an earlier fit. A low AUC means adopters and other projects looked alike
  before adoption, so the score separates them weakly.
- Mean |standardized difference|: 0.091 before matching, 0.139 after; 0 of 57 covariates above 0.25 (largest 0.24,
  total events). As in the earlier run, matching on the score did not tighten balance; the lookalikes are a little
  quieter than the adopters (fewer events, comments and pull requests), all within the 0.25 limit.
Suggested sentence: "The adopters' scoring model had an AUC of 0.62 (He et al.: 0.83-0.91); after matching, no
covariate differed by more than 0.25 standard deviations (mean 0.14), though lookalikes were slightly less active."
Affects: methods (matching), limitations (weak score; slightly less active lookalikes).

## C-022 · 2026-12-04 · Per-size check: ADDED AFTER SEEING RESULTS (discussion only; no verdict changes)
Asked by the author after reading RQ1: warnings and complexity are project totals, so do they rise only because the
code grew? pipeline/r/posthoc_per_size.R re-runs the main RQ1 model (same 354 adopters, 1,032 lookalikes, weights,
estimator, covariates) on project size and on warnings and complexity per 1,000 lines of code. Months with 0 lines of
code (1,768 of 14,530) have no per-size value and are left out of those two outcomes. Output:
results/analysis_posthoc/per_size.md and per_size.csv.
- Project size: +40.1% [+22.2, +60.6], steady from month 0 to month 3.
- Warnings per 1,000 lines: -7.8% [-16.7, +2.0], not clear (the range includes zero). The rise in warnings matches the
  growth in code; there is no sign that each line got more warnings.
- Complexity per 1,000 lines: +14.7% [+3.6, +27.1], clearly above zero and steady at months 0-3. The new code is more
  tangled per line, not only larger.
- No clear difference in the months before adoption for any of the three (0 of 5 each).
Caution: lines of code is still an adjustment in the model, so size is accounted for twice in the per-size outcomes.
He et al. do not run this check (they treat size as an adjustment only).
Suggested wording: label it as a check added after seeing the results, in the discussion, not the results.
Affects: discussion (RQ1), limitations (one line: added after seeing results).

## C-023 · 2026-12-04 · Per-size check on the Cursor data: ADDED AFTER SEEING RESULTS (discussion only)
pipeline/r/posthoc_per_size_cursor.R runs the C-022 check on the authors' Cursor panel with their own preparation and
model (from check_native_cursor.R). Sanity check passes: the totals reproduce Table 2 exactly (warnings +30.3%,
complexity +41.6%). Output: results/analysis_posthoc/per_size_cursor.md and .csv.
| Measure | Cursor | Claude Code (C-022) |
|---|---|---|
| Project size | +34.5% [+21.5, +48.9] | +40.1% [+22.2, +60.6] |
| Warnings per 1,000 lines | +1.6% [-5.0, +8.8], not clear | -7.8% [-16.7, +2.0], not clear |
| Complexity per 1,000 lines | +9.2% [+1.2, +17.8], clear | +14.7% [+3.6, +27.1], clear |
Reading: in both tools the rise in total warnings matches the growth in code, while complexity rises faster than the
code (each line more tangled). The two tools' ranges overlap on every row, so they cannot be told apart. This suggests
He et al.'s warnings finding is largely about projects getting bigger; their complexity finding survives the check.
Differences in setup, for the caution line: the Cursor run uses the authors' month encoding and no window weights; 14
of 21,699 Cursor months have 0 lines of code, against 1,768 of 14,530 ours (our panel includes months before any
code SonarQube could read).
Affects: discussion (RQ1 and the comparison with Cursor), limitations (added after seeing results).

## C-024 · 2026-12-04 · Exploration (dated note 21): ADDED AFTER SEEING RESULTS; no verdict changes
Write-up for the report: results/exploration/EXPLORATION.md (story in five points, tables, a suggested paragraph, limits).
Headline: the quality cost is mostly growth and bursts. Warnings track code size (C-022, C-023); complexity per line rises
modestly; most of that sits in the 36% of adopters whose code size jumped at least 1.5 times around adoption (lookalikes:
10.5%). Without them, nothing is clear (complexity per line +4.4% [-1.6, +10.8]). Neither the share of Claude-signed
commits nor what CLAUDE.md asks for separates the best projects from the worst. Tighter RQ3 windows: complexity per line
W1 +2%, W2 +11%, W3 +19%, not clear; grouping by the model actually used shows no difference.
Affects: a short exploration section or discussion paragraph; limitations (added after seeing results, several
groupings tried, jump rule chosen after seeing outliers).

## C-025 · 2026-12-04 · Exploration E6: ongoing coding projects only (ADDED AFTER SEEING RESULTS)
Asked by the author. Kept adopters that, before adoption, had a programming language, at least 1,000 lines of code and
commits in 3 of 6 months: 169 of 354 (left out: not a code language 20, under 1,000 lines 85, inactive 121). Details
and tables: results/exploration/EXPLORATION.md, section E6 and point 6.
- Lines added +71%: month 0 +274%, fading to +44% (not clear) by months 2-3, like Cursor's pattern.
- Totals (warnings +18%, complexity +24%, size +19%) were already rising before adoption (4-5 of 5 early months off
  zero), so they are not trustworthy for this group.
- Per line: warnings -1% [-7, +5], complexity +3% [-3, +9], flat before and after.
Reading: for ongoing coding projects, no sign that quality per line gets worse; the big full-sample effects come largely
from small, dormant or non-code projects. Exploration only; main verdicts unchanged.
Affects: exploration paragraph (this is probably its strongest point), limitations.

## C-026 · 2026-12-04 · Exploration E7: E1, E4a, E4c on ongoing coding projects (ADDED AFTER SEEING RESULTS)
Asked by the author. Same 169 adopters as E6. Table and reading: results/exploration/EXPLORATION.md, section E7.
- RQ3 windows per line: W1, W2, W3 flat and alike (complexity +6%, +5%, +2%). Newer windows: no difference.
- Model used: 4.6 or later (48) no change per line; 4.5 or earlier (17, description only) complexity +33%. Only hint
  anywhere that newer models do better; too few projects to rely on.
- Heavy Claude use (over 8% of commits signed, 49 adopters): complexity per line +15% [+0.0, +32], at the edge of clear;
  none and light about 0. A hint that the cost, where there is one, comes with heavy agent use.
- RQ2 size groups: nothing.
Affects: exploration paragraph (one sentence each on models and heavy use, as hints), limitations (many slices tried).

## C-027 · 2026-12-04 · Exploration: the one place to write from (ALL ADDED AFTER SEEING RESULTS)
results/exploration/EXPLORATION.md is now the single source for every analysis run after the locked results (C-022 to
C-026). Its top lists everything tried, the story in five points (strongest first), possible explanations (reasoning
only), a "For the report" section with what the text must and must not say, a suggested paragraph, future work, and limits.
Write from that file rather than from C-022 to C-026 one by one. Earlier suggested sentences in C-022 and C-024 are
superseded by its paragraph (E6, ongoing coding projects, is now the lead point).
How to present it: its own clearly titled section (for example "Exploratory analyses, added after seeing the results"),
about one page at most, after the locked results. Locked verdicts, tables and the abstract's findings stay unchanged; a
one-clause mention in the conclusion as "exploratory analyses suggest ..." is fine. Name the instructor's approval and
dated note 21. Limitations: many slices tried, rules chosen after seeing results.
Affects: new exploration section; discussion; limitations; future work; possibly the conclusion (one clause).

## C-028 · 2026-12-04 · Report layout decision by the author: exploration gets its own section
The author decided: the exploration (C-027, results/exploration/EXPLORATION.md) gets its own section in the report, not a
paragraph in the discussion. Place it after the locked results and before the discussion/conclusion, with a title that
makes its status obvious (for example "Exploratory analyses (added after seeing the results)"). About one page; follow
the "For the report" rules in EXPLORATION.md. Fit within the 7-8 page limit by trimming elsewhere if needed.
Affects: report structure (new section), outline.

## C-029 · 2026-12-04 · Exploration write-up: wording softened; report session to review it itself
In results/exploration/EXPLORATION.md: "came mainly from small, dormant or non-code projects" is now "appear to come
mainly from" (only the kept ongoing projects were run; the left-out ones were not run on their own), and the placement
text matches C-028. The author asks the report session to review EXPLORATION.md itself, check its numbers against the
output files, and reword as needed; its suggested paragraph is a starting point, not settled text.
Affects: exploration section wording.

## C-030 · 2026-12-14 · Show the averaging math as formulas (instructor's request at the talk)
The instructor asked that the report state how the "average" effect is computed, as a formula. The appendix already has
100(e^b - 1) and the combined score; add the averaging step, which makes every reported percent a geometric average.
Suggested block (method section or the appendix next to the existing formulas):
  gap for adopter i in month t:   tau_it = log(Y_it + 1) - log(Yhat_it(0) + 1)
      (actual minus the model's prediction without Claude Code, both on the log(x+1) scale)
  overall effect:                 b = sum_it w_it * tau_it,  with sum w_it = 1
      (equal weights over adopter-months after adoption; for RQ1 the window weights 0.68 / 0.63 / 1.52)
  percent change:                 100(e^b - 1) = 100( prod_it ((Y_it + 1) / (Yhat_it(0) + 1))^w_it - 1 )
      (the weighted geometric average of "actual / expected")
  gap between two groups (RQ2, RQ3): g = b_A - b_B, range g +- 1.96 * sqrt(SE_A^2 + SE_B^2); clear if the range excludes 0
      (pipeline/r/run_analysis.R:104-105; approximate, since groups can share lookalikes)
Plain-words example for the text: months at 2x and 0.5x expected average to 1x (no change) geometrically; a plain average
would say +25%. The +1 handles months with 0 warnings or lines (as in the original). 1.96 gives a 95% range.
The author says not to worry about the page limit for now; trim later.
Affects: method section and/or appendix (formulas).

## C-031 · 2026-12-14 · Combined model: window, file size and content together (ADDED AFTER SEEING RESULTS)
The instructor suggested testing window and CLAUDE.md size together because they may be tangled. They are: window 2 has
the longest files (50% large, median 144 lines, against 27%/97 in W1 and 23%/82 in W3), and W2 also had the largest
quality rise. Dated note 22 was written before running. Script pipeline/r/combined_model.R; results
results/analysis/combined/summary.md (and combined_estimates.csv).
Method (one paragraph): one effect per adopter from the same imputation (average gap between actual and predicted after
adoption), then one model on those effects with window, size third and LLM label together, so each factor is measured
with the other two held fixed. Ranges: 499 bootstrap redraws of repositories, refitting everything each time. Check: the
hand imputation matches didimputation exactly on the full sample (+32.65% / +60.38% / +112.75%).
Results (difference from W1, small, not Yes; lower is better; none clear except where noted):
  Large vs small:    warnings +28 [-16, +80]; complexity +38 [-10, +103]; combined +77 [-24, +266]
  Rated Yes vs not:  warnings -11 [-35, +20]; complexity -23 [-45, +8];   combined -32 [-63, +27]
  W2 vs W1:          warnings +10 [-24, +55]; complexity +38 [-9, +111];  combined +51 [-28, +216]
  W3 vs W1:          warnings -18 [-36, +9];  complexity +3 [-21, +41];   combined -15 [-50, +46]
  Medium vs small complexity +39 [+2, +97] is the only clear number of 15; treat as likely chance.
What the text should say: (1) holding window and content fixed, longer files still point to more warnings and
complexity, not less; the tangle with W2 does not explain the RQ2 result. (2) Files rated as giving quality instructions
point better on all three measures with size and window fixed: the same hint as the LLM check, still not clear. (3) W3 vs
W1 is roughly even once size is fixed; W2's extra cost shrinks only a little; later adopters still do not clearly do
better. (4) The window + size model alone (the instructor's version) tells the same story.
Must not say: that any factor clearly matters, or that the locked RQ2/RQ3 verdicts changed (they stand).
Placement: the further analyses section, or a short subsection after RQ3; page limit relaxed for now.
Affects: further analyses (or new subsection), method (one paragraph), possibly the conclusion (one clause).
