# Progress (last updated 2026-12-04)

Steps are grouped by research question. The SHARED block produces the data that all three RQs need.
Old labels: "Phase 1" in commits and results/ = step R1.1 (Cursor replication). "Phase 3 enumeration"
in prereg/rq3_windows.md = step S3. There was never a defined "Phase 2". The prereg file is frozen,
so its wording stays; this file is the vocabulary from now on.
Status: DONE / NEXT / TODO / DECIDE (a research decision is still missing).
Plain words used here: "ruleset" = the written rules for one question (a file in prereg/; the formal word is
pre-registration). "Locked" = committed before any result is looked at. "Dated note" = addendum.

## Shared steps (all three RQs wait on these)
| ID | Step | Status | Done when |
|---|---|---|---|
| S1 | SonarQube pilot on 5 repos, time one scan | PILOT DONE 2026-11-19: 35 Docker scans and 47 native scans (the skipped snapshots were rerun natively), all ok; results in pipeline/s1_pilot_protocol.md. Two scanners at once were about 1.4 times faster than one. Older note: stopped 3 times by low memory, each time during the first scan (SonarQube server 3.0 GB + scanner 1.65 GB inside Docker). To resume: free memory first (reboot, nothing else open), then `docker start sonarqube`, then `python pipeline/s1_pilot_runner.py` (resumable). Projects: results/pilot_repos.txt. Count job also paused, 1,990 slices saved, resume with `python pipeline/count_adopters.py --stage count`. Plan in pipeline/s1_pilot_protocol.md | scan time per repo-month known |
| S2 | Fix sample size and scan budget from the pilot | DECIDED 2026-11-19 by the author: about 150 adopters in W1-W3, each scanned from 6 months before to 4 months after its adoption month (11 monthly scans), lookalikes shared as in the paper; about 170 hours, run with 2 scanners at once. This replaces the earlier 100 h / 66 adopters figure (that assumed only 10 scans per project and no scanner overlap). The paper scanned every month of a fixed 20-month window for every project; ours is a stated deviation forced by the budget, and it means the overall effect averages only the first months after adoption. UPDATED 2026-11-20 (option A, chosen by the author before any scan): the count came out at 134 W1-W3 adopters with 700 pages, so the draw was extended to 800 pages (same seed) and gave 151. Matching found almost no shared lookalikes (443 distinct for 446 slots; the paper reused them), so W1-W3 is 594 projects, at most 6,534 scans, about 250 hours (unchanged months are skipped, so less). Kept all 151 adopters and 3 lookalikes each, as in the paper; W4 is then expected to be "not scanned: not enough time" under the W4 rule. Matching notes for the report: model AUC 0.59 (paper 0.83-0.91); balance mean difference 0.06 before and 0.11 after matching, none of 57 over 0.25, lookalikes slightly quieter (total events about 0.2) | numbers written down; fallback (smaller sample, RQ3 descriptive) decided |
| S3 | Enumerate Claude Code adopters; match 1:3 controls | DONE (main sample 2026-11-20, top-ups and W3 extras after; final counts in writing/changes_for_report.md C-017) | counts logged at every filter; cached, resumable |
| S4 | Monthly scans, build the outcome panel | DONE 2026-12-02: scans ended 06:02 at the cutoff (dated note 20). Final sample 354 adopters (W1 89, W2 122, W3 143) and 1,032 lookalikes (C-017). Panel: data/interim/panel_monthly.csv, 17,869 rows | one panel table, row counts reconciled |

Rulesets: all LOCKED and pushed (rq1, rq2, rq3, dated notes 1 to 20 in prereg/addenda/). R3.2 parked.
Analysis run ONCE on 2026-12-02 13:13 (commit 458475b): results/analysis/summary.md, headlines in C-018.
Only change after the run: the RQ3 trailer table (description only, no verdict), C-019.

## RQ1: does the Cursor pattern hold for Claude Code?
| ID | Step | Status | Done when |
|---|---|---|---|
| R1.1 | Replicate the paper on the Cursor data | DONE | see Record below |
| R1.2 | DiD (Borusyak) on the full Claude Code panel | DONE 2026-12-02: warnings +24.7%, complexity +52.6% (both "holds", similar to Cursor); lines added +139%, commits +32% (both above Cursor); velocity "does not hold" (gain does not fade) | static + monthly effects for 5 outcomes |
| R1.3 | Choose how to compare with the Cursor estimates | DRAFTED (prereg/rq1_comparison.md, not committed) | file committed before R1.2 results (REVIEW items confirmed 2026-11-18) |
| R1.4 | Inspect adopters whose results diverge | DROPPED 2026-12-02 (author): not done; listed as not done in the report's changes table | cases examined and explained |
| R1.5 | Re-check: rerun R1.2 without lookalikes showing agent-use signs | DONE as dated note 19 (locked before results): 88 lookalikes flagged, 4 adopters dropped; same verdicts | reported beside the main result |

## RQ2: do repos with better agent config files degrade less?
| ID | Step | Status | Done when |
|---|---|---|---|
| R2.1 | Write the ruleset: feature thresholds, groups, decision rule | DRAFTED (prereg/rq2_config_size.md, not committed) | file committed (all judgment calls confirmed 2026-11-18) |
| R2.2 | Extract features from each CLAUDE.md (needs adopter list only) | TODO (needs S3, R2.1) | one feature table, auto-generated files flagged |
| R2.3 | Hand-code about 50 files to validate the features | DONE 2026-11-22: 80% agreement on Yes vs not-Yes, kappa 0.54 (C-004); in the report's appendix | agreement with automatic features reported |
| R2.4 | DiD per group | DONE 2026-12-02: "not supported (not clear)"; LLM-label check "supported (not clear)" | effect on warnings and complexity per group |

R2.1 starting draft (agreed 2026-11-18; now SUPERSEDED by prereg/rq2_config_size.md, which uses size groups):
- Many CLAUDE.md files only point to AGENTS.md (for example the 10-byte text "@AGENTS.md"). Scoring the
  file by its own length would call those projects "no instructions" even when AGENTS.md is long.
- So score the COMBINED text: CLAUDE.md plus any file it imports with "@", ONE level deep only.
- Read both files as they were on the adoption date, not as they are today.
- Flag pointer-only files separately, so we can say how many there are.
- Include some pointer-only cases in the 50 files checked by hand (R2.3).
- Limits to state in the report: only one level of imports is followed; plain-text pointers ("see
  AGENTS.md") and symlinks are not followed (symlinks not yet checked); AGENTS.md is also read by other
  AI tools, so the instructions may not have shaped Claude Code alone.
- Related: the counting pass can only reach 1,000 files per exact file size, so pointer files are
  probably under-represented in it. The report must say how many files were out of reach.

## RQ3: do later model-release windows degrade less?
| ID | Step | Status | Done when |
|---|---|---|---|
| R3.1 | Write the ruleset for windows; Addendum 1 (dated note) sign-off | DONE | committed (585d618, a994ba1) |
| R3.2 | Addendum 2: continuous-trend regression spec | PARKED 2026-11-18 (optional bonus; not in the proposal) | if done after outcomes, label it as added after seeing results and report it whatever it shows |
| R3.3 | Addendum 3: W4 scan budget | DRAFTED and confirmed 2026-11-19 (prereg/addenda/2026-11-19_w4_budget.md); WAITING FOR THE AUTHOR'S COMMIT | committed before any outcome exists (the scan runner refuses to start until it is) |
| R3.4 | Merge-rule check: at least 50 treated repos per window | DONE: W1 89, W2 122, W3 143, no merging | window assignment fixed before per-window estimates |
| R3.5 | DiD per window | DONE 2026-12-02: W3 vs W1 "leans against (not clear)"; W2 largest; no clear trend. Trailer table (C-019): windows overlap in the models used | prereg decision rules applied as written |

R3.2 design, saved in case it is revived (my sketch, not agreed in detail): adoption-month cohorts from W1 to
W3 only (W4 never pooled); one effect per cohort on warnings and on complexity (same static effect as RQ1);
cohorts with fewer than 10 treated repos left out and listed; a straight line through the cohort effects,
weighted by precision; slope reported per month and per 6 months with a 95% CI. Trend toward less degradation
if the slope is below zero for both outcomes; strongly if the CI excludes zero for both. The paper has no trend
method (it only checks before/after-release cohorts and warns that small cohorts are noisy). The report must
say that RQ3 section 8.1's trend check was not specified in advance.

## Repo selection rules (DECIDED 2026-11-18)
Guiding rule: if the paper did not do it and Claude Code did not force it, we do not do it,
unless we can explain it in one sentence. (The submitted proposal, proposal.tex, has one such
sentence we are NOT following: see the lookalike rule below.)
Only forced differences from He et al. are kept:
- Adopter marker is CLAUDE.md (not Cursor files); dates Mar 2025 to Jun 2026 (Claude Code is newer).
- 4 months of follow-up instead of 6, so the latest W3 starters still count (cutoff 2026-10-01).
- We sample adopters instead of using all of them, because scans are slow (size set by S1/S2).
Everything else follows the paper:
- Same filters: at least 10 stars, non-fork; at least 6 months of history before adoption.
- Basic rule for lookalikes (from the paper): a lookalike must NEVER have adopted Claude Code, meaning it
  never has a CLAUDE.md during our observation period. The paper: "similar repositories from those never
  adopting Cursor during our observation period". How the paper decided "never adopted" is not visible in the
  text I read (my guess: no Cursor files in history). Settle the exact test when S3 is designed.
- Any primary language, as in the paper. The submitted proposal does not restrict languages (TypeScript/
  Python appear only in its feasibility counts), so only the LANGS limit in Feasibility.py goes.
- Lookalike repos (controls) are NOT filtered for other AI tools, as in the paper (its main analysis
  removed nothing). DECIDED 2026-11-18 by the author: the submitted proposal's Threats paragraph
  (proposal.tex line 70) says controls with agent config files or Claude commit trailers are excluded,
  but no reason for limiting it to controls could be given, so we follow the paper instead.
  The report must say we depart from that sentence, and why.
- Contamination is handled in two layers (DECIDED 2026-11-18), main result first, re-check after:
  1. MAIN result follows the paper: no lookalike is removed for other AI tools.
  2. RE-CHECK (step R1.5, PARKED 2026-11-18 as an optional bonus), only after the main result exists: rerun without lookalikes that show signs of
     agent use. Why: a lookalike with an AGENTS.md may have a contributor using Claude Code through an
     uncommitted personal CLAUDE.md that imports it, which we cannot see. (My reading of the proposal's
     Threats sentence; the sentence itself gives only the general reason that AI use is widespread. The
     personal-file mechanism is not yet checked against Claude Code's current docs.)
  Also, as in the paper (Section 4.3), split the Claude Code projects into "other AI tools too" vs
  "Claude Code only" and rerun each. Optional; not yet committed to.
  If R1.5 is revived: while selecting, RECORD the signs for each lookalike (agent files, Claude trailers) so the re-check
  needs no extra scans. The list of signs must be fixed and committed before any outcome is computed.
- ONE shared sample of adopters serves RQ1, RQ2 and RQ3, drawn at random from all eligible adopters.
- No equal numbers per window and no RQ2 oversampling at the start. Only if a window falls below 50
  treated repos, top up that window alone; otherwise the RQ3 merge rule applies.
Still to settle when the counting script is written: what counts as an adopter beyond "has a
CLAUDE.md" (e.g. auto-generated files), and how many spare repos to draw for dropouts.

## Where to start (2026-12-04)
State: data work and the one analysis run are DONE (scans ended 2026-12-02 06:02; final sample C-017; results in
results/analysis/summary.md, run 458475b, C-018; trailer table fixed in C-019; final-sample matching quality C-021).
The report is fully drafted in report/report.tex by the report session. It compiles on Overleaf to 7 pages with no
TODOs: results for RQ1-RQ3, Figures 1-3 drawn in TeX (pgfplots; numbers copied from results/analysis/ by
report/make_figdata.py), comparison, threats, abstract, conclusion and a rating appendix. C-001 to C-021 are all
handled. The report session syncs Overleaf with hash-checked patches (it refuses if the Overleaf text was edited by
hand since the last sync).
Exploration (2026-12-04, ALL ADDED AFTER SEEING RESULTS, approved by the instructor; locked verdicts unchanged):
dated note 21 (prereg/addenda/2026-12-04_exploration_plan.md) listed each item before it ran; each ran once. Single
write-up: results/exploration/EXPLORATION.md (every slice tried, story, explanations, rules for the report). Change log
C-022 to C-028. Main points: warnings track code size (for Cursor too); for ongoing coding projects (169 of 354, judged
before adoption) quality per line does not change and the speed gain fades like Cursor's; the big full-sample effects
come mainly from small, dormant or non-code projects, often with a size jump around adoption; no slice shows newer
models or longer CLAUDE.md files doing clearly better. C-028: the author decided the exploration gets its own report
section (about one page, after the locked results). The report session has not picked up C-022 to C-028 yet.
Background jobs: the scanner and supervisor are finished. The memory watchdog (C:\scan-data\memory_watchdog.ps1)
should be stopped if it is still running, and SonarQube can be shut down.
Next:
0. Report session: run writing/check_sync.py, add the exploration section (C-027, C-028) and the per-line
   points; author reads EXPLORATION.md's suggested paragraph first.
1. Author: read the full draft on Overleaf; list wording or content changes for the report session.
2. Keep the length at 7-8 pages (now 7). New compiles take 4-7 s on the free Overleaf plan, so watch the time limit
   if large content is added.
3. Author's to-dos: reply to the professor; delete the Azure resource group; maybe email the authors about the
   month-encoding flaw.

## Record
- 2026-12-04, exploration (design session): per-line checks on Claude Code and Cursor data (C-022, C-023), E1-E7
  (C-024 to C-026), write-up and handoff (C-027), own report section (C-028). Scripts in pipeline/r/posthoc_*.R and
  pipeline/r/explore*.R; outputs in results/analysis_posthoc/ and results/exploration/.
- 2026-12-02, report decisions (author): R1.4 dropped (the changes table lists it as not done); a "what this means
  for teams" paragraph added to the conclusion; no AI-use statement (the course says none is needed). Final-sample
  matching quality (C-021): AUC 0.62, largest balance difference 0.24 (limit 0.25); replaces the 243-adopter figures.
  The Windows-vs-Linux pilot difference (2026-11-21 entry below) is now a sentence in the report's threats.
- 2026-11-21, Azure VM pilot (Linux, same SonarQube 25.4 and scanner 8.4): 10 finished projects rescanned, 5 identical,
  5 differ. Causes found: Windows (the laptop) analyses files in dot-folders (.github, .run) that Linux skips; two React
  rules (typescript:S6747, S6766) fire on Windows but not on Linux. The paper used Linux, so the laptop differs from the
  paper's setup for some TS/JS and dot-folder files. VM not used for study scans; laptop kept as the single environment.
  Report as a threat; optional check recomputing warnings without those rules/files.
- 2026-11-21, Windows-specific scanner fixes (all committed): defer projects that time out (scanned later, 90 min);
  clone/checkout leaving out files whose names Windows rejects (':' '?' '*' trailing dots); UTF-8 reading of tool output;
  skip finished projects without re-cloning; failed months retried once. Projects with no analysable code (e.g. shell
  only) give empty metrics and drop out of the analysis.
- 2026-11-20, native R: R 4.3.3 with the 23 pinned packages runs natively (pipeline/r/setup_r_windows.R); it reproduces
  the Docker R1.1 static estimates exactly (results/native_check_cursor.csv). Docker is no longer needed.
- 2026-11-20, FINDING about the paper's code: the authors' notebook passes months as YYYYMM numbers to did_imputation, so
  event time across New Year is wrong (202501 - 202412 = 89). On their data 4,407 of 9,346 treated repo-months get
  impossible event times. Table 2 (static) is identical with a true month counter; Figure 3 (monthly) and the pre-trend
  coefficients change (pipeline/r/check_month_encoding.R). Our analysis uses year*12+month (dated note 5). The authors'
  code has no Wald pre-trend test, although the paper mentions one.
- 2026-11-20, analysis code: pipeline/run_all_analysis.py runs panel -> RQ2 sizes -> trailers -> R analysis; tested on
  planted data (pipeline/make_test_panel.py), which it recovers. RQ2 hand-check findings so far: about 40% of sampled
  files are /init-generated overviews at adoption; capture verified by 9 of 9 independent re-fetches.
- R1.1 (commit bbf9d9c): reproduced He et al. on the authors' Cursor data in a pinned Docker image
  (R 4.3.3, 23 packages). Table 2 is reproduced EXACTLY: all five outcomes, estimate and standard error
  to four decimals (warnings +30.27% vs paper +30.26%, complexity +41.63% vs +41.64%).
  Details: results/paper_vs_ours.md.
- Remaining gap, DECIDED: report as measured, do not investigate further. Three month-level figures
  from the paper's Figure 3 differ: lines added t=0 +284.7% vs +281.3% (3.4 pp, about 0.075 standard
  errors), lines added t=1 +49.1% vs +48.4%, commits t=1 +13.8% vs +14.5%. Cause not identified;
  no conclusion depends on it. Ruled out: month definition (t=0 is the paper's "first month"),
  percent formula, package snapshot date, run-to-run randomness, bias-corrected back-transform.
- Snapshot-date sensitivity check (pipeline/sensitivity.sh): 3 dates, all 155 estimates identical.
  The authors published no Docker image or R lock file, so their helper-package versions are unknown;
  this check shows that unknown does not affect our results (scope: Jul to Oct 2024 snapshots).
- The authors' notebook does not run as pinned (ggplot2 3.5.x `after_scale()` error, affects plot
  fill only). Their rendered HTML static table matches ours to 3 decimals.
- SonarQube 25.4 community image pulled (logs/sonarqube_pull.log). Progress slides committed.
- references/he2026_claims.md: the paper's key numbers and design facts, quoted with section numbers.
  CLAUDE.MD points to it.

## Open questions
- Follow-up length: the paper requires at least 6 months of observations before and after adoption;
  the proposal and the RQ3 ruleset use at least 4 months of follow-up. Keep 4 and state the
  deviation (plus an optional rerun on repos with 6+ months of follow-up, if enough qualify).
  DECIDED 2026-11-18: keep 4. Reason (the author's recollection, assumed; it was not written down at the
  time): follow-up runs to Oct 1 2026, so 4 months lets the third time group reach Jun 1 2026 and cover the
  Opus 4.7 and 4.8 releases. Also, the speed test looks at months 0 to 3, which needs 4 months of data.
- 50-project minimum (RQ2 groups, RQ3 windows): DECIDED 2026-11-18, keep. It is a judgment call, not a
  measured threshold; the aim is a decent sample in each group. Say so plainly if asked.
- RQ1 "mixed" category: DECIDED 2026-11-18, keep it, because it stays closer to the paper's description
  (the gain is significant only in the first two months).
- RQ2 groups: DECIDED 2026-11-18, a median split into two. Idea parked by the author: three or more groups
  later, to look for a trend. Only if each group would still have at least 50 treated repos (decide after S2).
- Rust: DECIDED 2026-11-19, treat it as the paper does. The paper kept its 24 Rust repos among the 806 and ran the
  same SonarQube on all of them, with no special handling in the text I read. So Rust repos stay in, outcomes are
  whatever SonarQube Community 25.4 reports (the pilot showed it counts no Rust lines), and the report states the
  limit. Could not check this in the authors' data: the panel has no language column.
- SonarQube setup, DECIDED 2026-11-19 by the author: run natively (no Docker, no WSL), using the exact 25.4.0.105899
  files copied out of the Docker image, portable Java 21, scanner 8.4.0.16527 and Node 22, all in C:\scan-data\tools.
  Check passed: line counts identical to the Docker pilot on 4 snapshots. Native is about 27% slower per scan in a
  first test (Windows Defender real-time scanning is on; excluding C:\scan-data is the author's call). Earlier notes
  on the options: Docker on Windows Home needs WSL, and its VM held about 5 GB, which kept
  getting the jobs stopped for low memory. The author prefers a native (no WSL) setup. The 25.4.0.105899 zip is no
  longer on SonarSource's server (only 26.11 is). Options: copy the exact 25.4 files out of the Docker image and run
  them natively with a portable Java 21 (check: same line counts as the Docker pilot); or use 26.11 (a different
  version, needs a stated deviation); or stay with Docker and run lean. Work-project Docker leftovers
  (aeternum containers removed 2026-11-19; adb-container, images, volumes, networks remain) await the author's okay.
- Lookalike matching data source (S3), OPEN 2026-11-19: the author wants the paper's method (propensity score on
  lagged GHArchive activity covariates), not a simpler one. The free ClickHouse public playground (github_events,
  play.clickhouse.com) was tested and is NOT usable: it has no events from 2024-07 to 2025-08 and only part of
  2025-09, and is complete only from 2025-10 to 2026-06. The route is the free BigQuery sandbox (no card, 1 TiB of
  queries a month). It depends on a dry-run size check of `githubarchive.month.202501` in the BigQuery console
  (only the author can do it: it needs a Google sign-in). RESULT 2026-11-19: 8.2 GB per month for 4 columns, so about
  180-260 GB for 22-30 months, which fits the free 1 TiB a month with room for 3-4 passes. DECIDED: follow the paper's
  matching with the free BigQuery sandbox. The authors' method (scripts/matching_complex.py): for each adoption
  month, up to 10,000 sampled candidate repos (at least 10 stars, active that month); covariates = for each of the 6
  months before adoption plus one bucket for everything earlier: distinct users, stars, forks, releases, pull
  requests, issues, comments, total events, and age; logistic regression on standardized covariates gives the
  propensity score; for each adopter take the 3 candidates with the closest score that have the SAME primary
  language. A candidate can be reused by different adopters (that is why the paper has 1,380 controls for 806
  adopters), so shared lookalikes are part of the paper's method. Planned approximations, to state in the report:
  "at least 10 stars ever" is computed from the archive window, and "everything earlier" covers only events since
  the start of our window, not all history back to 2011.
- Study scan runner, BUILT 2026-11-19: pipeline/make_study_list.py (adopters + lookalikes -> data/interim/study_projects.csv,
  each with its scan window: 6 months before to 4 after the adoption month) and pipeline/scan_study.py (native SonarQube,
  2 scanners, resumable, records the authors' 8 metrics, deletes each clone when done). It REFUSES to run unless the
  prereg/ rulesets are committed and unchanged (the lock check; tested: it flagged the uncommitted W4 note). One trial
  scan reproduced the known line count (28,026) and returned all 8 metrics. The count job was restarted with --pages 700
  (about 7,000 files) so the sample yields about 150 adopters in W1-W3. NEXT: commit prereg/addenda/2026-11-19_w4_budget.md
  (R3.3) and the new scripts; when the count job finishes: adopters-bq, candidates, score, match, make_study_list, scan_study.
- Lookalike matching, BUILT 2026-11-19 (not yet run on real adopters): pipeline/match_extract_bq.py (done: table
  match.repo_month in the author's BigQuery sandbox, 14.6M repo-month rows, read 239 GB) and
  pipeline/match_lookalikes.py (stages adopters-bq, candidates, score, match, report; selftest passes on made-up data).
  Needs data/interim/count_sample_files.csv (the count job's report stage). Free-allowance use so far this month:
  239 GB of 1,100; the rest of the pipeline needs about 270 GB more. CHANGES FROM THE PAPER, to state in the report:
  one scoring model fitted on all adoption months together (about 9 adopters a month is too few for 60 inputs per
  month); a lookalike must never have had a CLAUDE.md (instead of never adopting Cursor); stars, "everything
  earlier" and age use archive events since Jan 2024 only. Run it with C:/scan-data/venv-matching/Scripts/python.exe.
- Count job (S3 part 1): restarted 2026-11-19 after the setup question was settled, running alongside the pilot
  (it needs the network, not memory); 2,210+ slices were saved before.
- Deadline, UPDATED 2026-11-19: the author's presentation is on the 14th (Dec 14, month assumed). The earlier
  Dec 2 report date came from the proposal's schedule and is not confirmed as firm. With scans from about Nov 24
  to Dec 5, S2 can aim higher than 66 adopters: about 150 is reachable if lookalikes are shared (about 155 hours)
  or if two scanners run at once. Runner now has --workers N (parallel projects, 1 to 2 GB of memory each).
  To confirm: is the written report also due on the 14th?
- Control contamination: the paper kept controls with other AI tools and ran robustness subsets;
  the proposal excludes controls with agent config files or Claude commit trailers. DECIDED 2026-11-18:
  follow the paper and keep them (see "Repo selection rules"); the report must note the departure from
  the proposal.
- The "How to run" section in CLAUDE.md is still unfilled; the replication now runs, so it can be.
- Not read yet in the paper: Section 3.4 and 4.2 (velocity-quality panel analysis, stretch goal),
  the discussion, and the appendix.
