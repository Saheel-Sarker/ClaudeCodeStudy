# Progress (last updated 2026-11-18)

Steps are grouped by research question. The SHARED block produces the data that all three RQs need.
Old labels: "Phase 1" in commits and results/ = step R1.1 (Cursor replication). "Phase 3 enumeration"
in prereg/rq3_windows.md = step S3. There was never a defined "Phase 2". The prereg file is frozen,
so its wording stays; this file is the vocabulary from now on.
Status: DONE / NEXT / TODO / DECIDE (a research decision is still missing).

## Shared steps (all three RQs wait on these)
| ID | Step | Status | Done when |
|---|---|---|---|
| S1 | SonarQube pilot on 5 repos, time one scan | NEXT | scan time per repo-month known |
| S2 | Fix sample size and scan budget from the pilot | TODO | numbers written down; fallback (smaller sample, RQ3 descriptive) decided |
| S3 | Enumerate Claude Code adopters; match 1:3 controls | TODO | counts logged at every filter; cached, resumable |
| S4 | Monthly scans, build the outcome panel | TODO | one panel table, row counts reconciled |

Pre-registration gate: R2.1, R3.2 and R3.3 must be committed before the first outcome is computed,
and so must the list of agent-use signs for R1.5.
Data folders data/raw and data/interim are still empty.

## RQ1: does the Cursor pattern hold for Claude Code?
| ID | Step | Status | Done when |
|---|---|---|---|
| R1.1 | Replicate the paper on the Cursor data | DONE | see Record below |
| R1.2 | DiD (Borusyak) on the full Claude Code panel | TODO (needs S4) | static + monthly effects for 5 outcomes |
| R1.3 | Choose how to compare with the Cursor estimates | DECIDE | method written down before R1.2 results |
| R1.4 | Inspect adopters whose results diverge | TODO (needs R1.2) | cases examined and explained |
| R1.5 | Re-check: rerun R1.2 without lookalikes showing agent-use signs | TODO (needs R1.2) | result compared with main; sign list committed beforehand |

## RQ2: do repos with better agent config files degrade less?
| ID | Step | Status | Done when |
|---|---|---|---|
| R2.1 | Pre-register: feature thresholds, groups, decision rule | DECIDE | committed file in prereg/, like rq3_windows.md |
| R2.2 | Extract features from each CLAUDE.md (needs adopter list only) | TODO (needs S3, R2.1) | one feature table, auto-generated files flagged |
| R2.3 | Hand-code about 50 files to validate the features | TODO | agreement with automatic features reported |
| R2.4 | DiD per group | TODO (needs S4, R2.1) | effect on warnings and complexity per group |

R2.1 starting draft (agreed 2026-11-18; NOT yet committed in prereg/, so still changeable):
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
| R3.1 | Pre-register windows and rules; Addendum 1 sign-off | DONE | committed (585d618, a994ba1) |
| R3.2 | Addendum 2: continuous-trend regression spec | TODO | committed before any outcome exists |
| R3.3 | Addendum 3: W4 scan budget | TODO (needs S2) | committed before any outcome exists |
| R3.4 | Merge-rule check: at least 50 treated repos per window | TODO (needs S4) | window assignment fixed before per-window estimates |
| R3.5 | DiD per window | TODO (needs R3.4) | prereg decision rules applied as written |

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
- Any primary language, as in the paper. The submitted proposal does not restrict languages (TypeScript/
  Python appear only in its feasibility counts), so only the LANGS limit in Feasibility.py goes.
- Lookalike repos (controls) are NOT filtered for other AI tools, as in the paper (its main analysis
  removed nothing). DECIDED 2026-11-18 by the author: the submitted proposal's Threats paragraph
  (proposal.tex line 70) says controls with agent config files or Claude commit trailers are excluded,
  but no reason for limiting it to controls could be given, so we follow the paper instead.
  The report must say we depart from that sentence, and why.
- Contamination is handled in two layers (DECIDED 2026-11-18), main result first, re-check after:
  1. MAIN result follows the paper: no lookalike is removed for other AI tools.
  2. RE-CHECK (step R1.5), only after the main result exists: rerun without lookalikes that show signs of
     agent use. Why: a lookalike with an AGENTS.md may have a contributor using Claude Code through an
     uncommitted personal CLAUDE.md that imports it, which we cannot see. (My reading of the proposal's
     Threats sentence; the sentence itself gives only the general reason that AI use is widespread. The
     personal-file mechanism is not yet checked against Claude Code's current docs.)
  Also, as in the paper (Section 4.3), split the Claude Code projects into "other AI tools too" vs
  "Claude Code only" and rerun each. Optional; not yet committed to.
  While selecting, RECORD the signs for each lookalike (agent files, Claude trailers) so the re-check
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
  the proposal and RQ3 pre-registration use at least 4 months of follow-up. Keep 4 and state the
  deviation (plus a sensitivity check at 6 if enough repos qualify), or change? Research decision, mine.
- Control contamination: the paper kept controls with other AI tools and ran robustness subsets;
  the proposal excludes controls with agent config files or Claude commit trailers. DECIDED 2026-11-18:
  follow the paper and keep them (see "Repo selection rules"); the report must note the departure from
  the proposal.
- The "How to run" section in CLAUDE.md is still unfilled; the replication now runs, so it can be.
- Not read yet in the paper: Section 3.4 and 4.2 (velocity-quality panel analysis, stretch goal),
  the discussion, and the appendix.
