# Final report outline (FROZEN on 2026-11-28; a snapshot of the plan, no longer updated)

Status: the design-review cutoff has passed and the outline was checked against `prereg/` (dated notes 1 to 16) and the
log (C-001 to C-011). From here on, `report/report.tex` is the working file. If the outline and the design notes ever
disagree, the locked notes and the results decide.

Title: **Does the Cost of Speed Persist? Replicating Agentic-AI Adoption Effects on Velocity and Code Quality with
Claude Code Adopters** (the proposal's title).

Reading guide
- Status: **READY** = can be drafted now. **WAITING** = needs scan results (scans stop 2026-12-01, one analysis after).
  **UNCLEAR** = needs your decision.
- Rule for the proposal: the report must not contradict it. Where it departs, one sentence says what changed and why
  (collected in 4.4).
- Rule for what to show (dated note 14, `prereg/addenda/2026-11-22_reporting_minimum.md`): every "minimum" item is in
  the main text whatever it shows, and every check is a row in ONE shared checks table. Extras may go in an appendix;
  dropping a minimum item or a check is not allowed. The note does not fix layout or wording.
- Design review cut-off is 2026-11-27 (dated note 7); after it only fixes. Recheck this outline against `prereg/addenda/`
  on that date.
- Sync: the design session's settled changes are logged in `writing/changes_for_report.md`; my cursor is in
  `report/sync_state.md`. Table and figure formats follow `results/README.md` (fake test outputs in `data/test/out/`).
- No Claude Code results exist yet, and none belong in this file.
- Format: IEEE two-column, 10 pt. Page limit: UNKNOWN (guess about 5). Voice: "I".

---

## Abstract  (WAITING, written last)
Three or four sentences: what He et al. found, what I replicate and extend, what I found, one limit.

## 1. Introduction  (READY)
A story in six short paragraphs; each sets up the next.
1. **Scene:** "Since AI coding agents arrived, they have become steadily more common in software work", and the field
   keeps moving toward AI-forward development. (One number or citation would help: OPEN, only if a real one is found.)
2. **Promise:** agents write a lot of code fast.
3. **Warning:** He et al. studied 806 Cursor adopters: the speed gain faded after about two months, while warnings
   (+30.3%) and complexity (+41.6%) stayed up. Large changes are the kind Kamei et al. link to defects, and complexity
   slows review and release. (Numbers from `references/he2026_claims.md`.)
4. **Twist:** that evidence is from Jan 2024 to Mar 2025. Newer models have been released since and teams guide agents
   with configuration files. In my experience sloppy agent output has become less common (my observation; RQ3 tests
   it). So the cost may look different now.
5. **Question:** does the cost still appear for Claude Code adopters, and does it shrink with larger instruction files
   or in later model-release windows? Either answer is a result.
6. **What I do:** replicate on Claude Code adopters, extend with two questions, one-line answer (WAITING),
   contributions (exact reproduction of Table 2; a Claude Code panel; two extensions), one-sentence roadmap.
- Scope sentence: adopters run to June 2026, so the newest releases (Opus 5, 5.5) are mostly outside the data.

## 2. Research Questions  (READY)
- One lead-in: one factor varies (Cursor -> Claude Code adopters); the pipeline stays; RQ2 and RQ3 extend it.
- The three questions word for word from `proposal.tex`. One or two sentences of motivation each (RQ2: Firefox's
  `CLAUDE.md` importing `AGENTS.md`; RQ3: windows are a proxy, associations only).
- Candidate to fold into the Introduction if pages are short.

## 3. Related Work  (READY, short)
- Agarwal et al. 2026 (same design, autonomous agents, warnings about +18%, complexity about +39%; not Claude Code).
- Chatlatanagulchai et al. 2025 (253 `CLAUDE.md` files, descriptive). One sentence linking to our hand check
  (**TO VERIFY**: the "about 40% `/init`-generated" figure has no results file).

## 4. Approach
### 4.1 Reproducing the original study  (READY)
- Authors' Cursor data, pinned environment; Table I paper vs ours, all five Table 2 outcomes match to four decimals;
  three month-level figures differ slightly (largest gap 3.4 points, cause unknown). `results/paper_vs_ours.md`.
- Month encoding: the released code passes YYYYMM numbers (Dec 2024 to Jan 2025 = 89 months); I use a true month
  counter; overall effects identical, monthly ones differ across year boundaries. Factual wording only; not listed as a
  contribution. `prereg/addenda/2026-11-20_month_counter.md`. Ask the professor first (open to-do).
- The professor (2026-11-27) called 281% vs 284.7% for lines added in month 0 "close enough" (C-008); optionally one
  sentence in RQ1 saying so.
- Settled size of the effect (C-003, `results/cursor_months.csv`): with the authors' encoding I reproduce their printed
  months within 1 to 3 points; the counter fix moves months 1 to 3 by at most about 5 points (month 0 unchanged), same
  story. One sentence: "a date-encoding error shifts the paper's monthly estimates by up to about 5 points without
  changing its conclusions."

### 4.2 Data  (READY; counts WAITING)
- **Adopters:** non-fork, at least 10 stars, commits a `CLAUDE.md`, adoption Mar 2025 to Jun 2026, at least 6 months
  before and 4 after. About 984 thousand files found, about 32 thousand eligible (`results/count_pass_summary_800pages.txt`).
- **One shared sample** for all three questions (dated note 7): about 430 adopters as of dated note 10 (**final count
  WAITING**), scanned until 2026-12-01 and analysed once. The two earlier windows are oversampled on purpose so each
  reaches 50 treated repositories; RQ1 weights each repository back to its window's share of eligible adopters
  (dated note 7). An adopter counts only if it and at least one lookalike were scanned in full.
- **Current counts (C-008, labels not outcomes; final from the analysis run):** 432 adopters; RQ3 windows 91 / 125 / 216
  (all above the merge threshold of 50; W4 not scanned). The professor asked whether eligibility is per window and
  suggested looser filters or a lower threshold; the author answered that eligibility uses each repository's own
  adoption date and all windows already exceed 50, so both stay as written.
- **Scanning and retries (C-009, C-010, dated note 16):** every month gets two tries; a month that times out twice at
  90 minutes counts as missing, like one that failed twice. Once a project has a month that will never be scanned, its
  remaining months are recorded `not_scanned` ("project already incomplete") and the project is left out under the
  full-scan rule. Largest projects are the ones most likely lost (first case: `PostHog/posthog-foss`, 2.3 million
  lines). Sample log should count projects left out for unscannable months (`not_scanned` months counted in that group).
- **Lookalikes:** 1:3 by propensity score on GH Archive activity, same language, never had a `CLAUDE.md`.
  `results/match_summary.txt` (balance 0.059 before, 0.109 after). **TO VERIFY:** the scoring-model AUC (0.59 in notes,
  no results file) and which sample the balance numbers describe (the file covered 243 adopters; now larger).
- **Outcomes:** commits, lines added, SonarQube warnings, cognitive complexity, duplication; monthly scans from 6 months
  before to 4 after adoption.
- **Language gap (dated note 11):** SonarQube Community 25.4 does not analyse Rust, C, C++ and some others, and skips C#;
  about a third of scans are affected. The original used the same tool and likely had the same gap. Main tests keep all
  projects; one check keeps only analysed languages (TypeScript, JavaScript, Python, Java, PHP, Kotlin, Go, Ruby,
  Scala), with weights recomputed on that subset; if a rule (50 per group or window) fails there, that check is a
  description only; counts kept and dropped, by language, are reported.

### 4.3 Method  (READY for rules)
Borusyak imputation DiD, log(x+1), percent = exp(beta) - 1 (two plain sentences with one example). Rules were committed
before any result (dated notes); anything later is labeled "added after seeing results". Use "pre-registration" once.
- **RQ1:** verdict for lines added (holds / mixed / does not hold / not shown) and for warnings and complexity (holds /
  mixed / not shown; quality has no "does not hold"); commits and duplication get no verdict; Claude Code vs
  Cursor per outcome ("differs" / "cannot be told apart") with a note that the studies average different follow-up
  lengths; pre-trend check. Cursor months 0 to 3 re-estimated from the authors' data for a like-for-like figure
  (dated note 12); these re-estimated months never replace the paper's printed numbers in Table 1 and no verdict uses
  them. `prereg/rq1_comparison.md`.
- **RQ2:** instruction size = lines of `CLAUDE.md` plus one level of `@` imports at the adoption commit; **three equal
  groups** (small, medium, large); large vs small on warnings, complexity and a "golf total" (log(warnings+1) +
  log(complexity+1)); four labels (supported / leans supported / leans against / not supported), each tagged clear or
  not clear; the cuts (in lines) are computed once from sizes only and reported; a group under 50 treated repositories
  means description only; shape small to medium to large is described as lower / higher / no clear difference, no
  verdict. `prereg/rq2_config_size.md` + dated note 10.
  - **RQ2 setup must report (C-001, dated note 15):** per size third, the share of adopters the LLM rated Yes, with the
    number labelled, next to the hand-check agreement. Labels only, not outcomes: current 52% / 70% / 85% (432
    adopters, cuts 76 and 137 lines); final from `rq2_setup.csv`. If labels are not finished for the final sample, report the shares on the adopters
    labelled and say how many.
  - **Labelling (C-004, C-005):** rubric v1; all study adopters labelled by fresh helper agents (298 Yes, 78 Partly,
    56 No; side test 298 vs 134). Hand check of 50 files: Yes vs not-Yes 80% agreement, kappa 0.54 (range 0.29 to
    0.77); three categories 72%, kappa 0.43. Size vs rating Spearman 0.47. Production labels agree with the earlier
    LLM rater 92%. Spot check of 10 files: 7 to 8 matched. One batch was redone because the rater skimmed.
    Late adopters get a final mini round before the cutoff. Full numbers go in an appendix.
- **RQ3:** windows from two release dates, 2025-09-29 (Sonnet 4.5) and 2026-02-05 (Opus 4.6); W3 vs W1 with the same
  labels and golf total; velocity per window (is lines added still up at months 2 and 3); merge rule (at least 50 per
  window; if windows merge, compare the earliest and latest left; if all merge, only the trend check); shape W1 to W2
  to W3 described, no verdict; trend check (slope per year with a 95% range, descriptive); trailer validation (how
  often commits name a model, per window; descriptive, optional). W4 is reported as "not scanned: not enough eligible
  adopters or time", with the counts. `prereg/rq3_windows.md` + dated notes 3, 4, 13.

### 4.4 Changes from the proposal  (READY)
One short table. Update rows as the design settles.
| Proposal said | Report does | Why |
|---|---|---|
| about 300 adopters | 432 adopters (W1 to W3), 3 lookalikes each, 1,698 projects; one sample for all questions, early windows oversampled; W3 extras cut at the Dec 1 cutoff (C-008) | scan speed allowed more; RQ3 needs 50 per window |
| exclude controls with agent files or trailers | controls only need no `CLAUDE.md`, as in the paper | no reason to filter only controls; listed as a threat |
| RQ2: several file features, split by quality-instruction mentions | size in three groups; an LLM content label as a check | simple and objective; content label added after the hand check showed size tracks content only roughly |
| TypeScript and Python | any language; a check on analysed languages only | as in the paper; SonarQube gap |
| original replication package, 20-month window | same SonarQube and metrics, own pipeline, 6 months before to 4 after | scan budget |
| (not in the proposal) Figure 1 uses Cursor months re-estimated | Cursor months 0 to 3 re-estimated from the authors' data (C-008, dated note 12) | like-for-like comparison |
| (not in the proposal) full-scan rule | I leave out any project with a month that could not be scanned; the original keeps an unbalanced panel and does not report how failed scans were handled (C-011; He et al. Sec. 3.2) | a missing month would bias a monthly panel; one sentence, if space allows |

## 5. Results  (WAITING; empty shells until the one analysis runs after 2026-12-01)
Minimum items from dated note 14, all in the main text:
- 5.1 Sample: counts per window (this also gives the RQ3 merge-rule numbers), failed or skipped scans, and projects
  left out because of unscannable months (C-009, C-010).
- 5.2 RQ1: three verdicts; pre-trend result per outcome; short look at diverging adopters (promised in the proposal).
  - Table 1 (C-007): five outcome rows; columns Cursor (paper), Claude Code (ours), gap ("differs" / "cannot be told
    apart"), pattern holds? (verdict for lines added, warnings, complexity only). Note: the studies average different
    follow-up lengths; Figure 1 is the like-for-like view.
  - Figure 1 (C-007): five small graphs, two rows (speed: commits, lines added; quality: warnings, complexity,
    duplicated lines). Each: Claude Code and Cursor (re-estimated) as two lines over months 0 to 3 with shaded 95%
    bands; months -6 to -1 faint on the left. Paper's printed points may be marked. Plan for 5; commits and
    duplicated lines can move to an appendix if space is tight.
- 5.3 RQ2: label and tag for large vs small on warnings, complexity, golf total; Figure 2 (C-007): three dot-and-whisker
  graphs (warnings, complexity, golf total), small/medium/large as dots with 95% bars, same y-axis, lower is better;
  optional box plot of instruction-file sizes per group in the setup; for a mixed result write "mixed" (not "a tie")
  and say which way the golf total leans; the confounder check (how closely
  instruction size tracks project size, for all adopters and for readable languages only); hand-check agreement, kappa and Yes rate above vs below median.
- 5.4 RQ3: figure in Figure 2's style with W1, W2, W3 (C-007); W3 vs W1 labels; per-window velocity (lines added still up at months 2 and 3); adopters per window; the
  limit that windows show which models existed, not which were used.
- 5.5 **Shared checks table** (one row per check, one column per RQ, a short result in each cell): readable languages
  only (RQ1, RQ2, RQ3); original sample only and window weighting (all three); median split (RQ2); LLM label (RQ2);
  each RQ2 group's window mix (RQ2, may go in an appendix); trend check (RQ3).

## 6. Comparison of Results  (WAITING; the template's second most important section)
Claude Code vs Cursor, outcome by outcome; for each difference a reason and a study that would test it. Do size or
window explain it? Same direction as Agarwal et al.? Plausible reasons: different tool and models, shorter follow-up,
sampled adopters, weaker matching, the language gap. Discuss checks only where they change the story.

## 7. Threats to Validity  (READY for the list)
Controls may use other AI tools; model per repo unobserved (windows are a proxy, associations only); instruction size is
a rough stand-in for content (one import level, pointer-only files, `AGENTS.md` read by other tools; the LLM label
check addresses part of this); four-month follow-up; **the full-scan rule drops the projects hardest to scan, which are the largest** (C-009);
matching quality; **the language gap** (about a third of scans);
the month-encoding choice; **single laptop, Windows only** (C-006: file names Windows disallows are skipped; 5
projects, all but one under 1% of files; `100mslive/100ms-docs` lost 4,140 of 10,280 generated-doc files); **rubric
gaps** (C-004: project-specific rules and templates, documentation-only repos, process rules). Scope: adoption runs to June 2026, so Opus 5 and 5.5 are mostly outside the data.

## 8. Conclusion  (WAITING)
One sentence per question, then future work (rerun once adopters of the newest models have follow-up; the proposal's
stretch goal, a panel GMM analysis, was not done).

## References and AI-use statement
References from `proposal.bib` plus Borusyak et al. (check details). AI-use statement: **UNCLEAR**, depends on policy.

---

## Judgment calls (please check)
1. Reproduction first in Approach, as in the group paper.
2. Added Research Questions, Related Work and Threats; the template has none, the proposal has the first two.
3. Dropped the proposal's smaller differences that don't contradict anything.
4. Month-encoding finding kept in Approach, not a contribution.
5. The shared checks table sits in Results (5.5); dated note 14 allows any layout.

Page budget: the minimum list and checks table add about half a page. Expect to trim Approach, Related Work and
Research Questions first; protect Results and Comparison.
