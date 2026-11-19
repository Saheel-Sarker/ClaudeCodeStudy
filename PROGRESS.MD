# Progress (last updated 2026-11-18)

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
| S1 | SonarQube pilot on 5 repos, time one scan | PILOT RUN DONE 2026-11-19: 35 scans all ok, results in pipeline/s1_pilot_protocol.md; 12 snapshots of two projects still to rerun after a skip bug fix. Older note: stopped 3 times by low memory, each time during the first scan (SonarQube server 3.0 GB + scanner 1.65 GB inside Docker). To resume: free memory first (reboot, nothing else open), then `docker start sonarqube`, then `python pipeline/s1_pilot_runner.py` (resumable). Projects: results/pilot_repos.txt. Count job also paused, 1,990 slices saved, resume with `python pipeline/count_adopters.py --stage count`. Plan in pipeline/s1_pilot_protocol.md | scan time per repo-month known |
| S2 | Fix sample size and scan budget from the pilot | DECIDE (pilot rule gives about 66 adopters at 100 h, below 150, so the fallback applies; see protocol) | numbers written down; fallback (smaller sample, RQ3 descriptive) decided |
| S3 | Enumerate Claude Code adopters; match 1:3 controls | TODO | counts logged at every filter; cached, resumable |
| S4 | Monthly scans, build the outcome panel | TODO | one panel table, row counts reconciled |

Rulesets: R1.3, R2.1 and R3.3 must be locked (committed) before the first outcome is computed,
R1.5 is parked; if revived and meant to count as locked in advance, its sign list must be committed first.
Data folders data/raw and data/interim are still empty.

## RQ1: does the Cursor pattern hold for Claude Code?
| ID | Step | Status | Done when |
|---|---|---|---|
| R1.1 | Replicate the paper on the Cursor data | DONE | see Record below |
| R1.2 | DiD (Borusyak) on the full Claude Code panel | TODO (needs S4) | static + monthly effects for 5 outcomes |
| R1.3 | Choose how to compare with the Cursor estimates | DRAFTED (prereg/rq1_comparison.md, not committed) | file committed before R1.2 results (REVIEW items confirmed 2026-11-18) |
| R1.4 | Inspect adopters whose results diverge | TODO (needs R1.2) | cases examined and explained |
| R1.5 | Re-check: rerun R1.2 without lookalikes showing agent-use signs | PARKED 2026-11-18 (optional bonus) | only if time allows. To count as locked in advance, commit the sign list before any outcome is computed; otherwise label it as added after seeing results |

## RQ2: do repos with better agent config files degrade less?
| ID | Step | Status | Done when |
|---|---|---|---|
| R2.1 | Write the ruleset: feature thresholds, groups, decision rule | DRAFTED (prereg/rq2_config_size.md, not committed) | file committed (all judgment calls confirmed 2026-11-18) |
| R2.2 | Extract features from each CLAUDE.md (needs adopter list only) | TODO (needs S3, R2.1) | one feature table, auto-generated files flagged |
| R2.3 | Hand-code about 50 files to validate the features | TODO | agreement with automatic features reported |
| R2.4 | DiD per group | TODO (needs S4, R2.1) | effect on warnings and complexity per group |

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
| R3.3 | Addendum 3: W4 scan budget | TODO (needs S2) | committed before any outcome exists |
| R3.4 | Merge-rule check: at least 50 treated repos per window | TODO (needs S4) | window assignment fixed before per-window estimates |
| R3.5 | DiD per window | TODO (needs R3.4) | prereg decision rules applied as written |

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

## Where to start
1. Review diffs and commit pending changes (CLAUDE.MD, PROGRESS.MD, results/paper_vs_ours.md, references/).
2. S1: plan, then run, the pilot. It is the critical path.
3. While scans run (or before): R2.1, R3.2 and R1.3 need no scan data.
4. After S1: decide whether the schedule slip (data collection was due Nov 2-15) triggers the fallback.

## Record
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
