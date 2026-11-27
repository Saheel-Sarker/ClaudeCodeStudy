# From the proposal to the report: what carries over, what must change

Source: `proposal.tex` (submitted, read in full 2026-11-20; table updated 2026-11-27). Purpose: keep the report consistent with the proposal the
professor approved, and make every change from it visible. Not an outline; no results (none exist yet).

## Carries over almost as is

**Title.** "Does the Cost of Speed Persist? Replicating Agentic-AI Adoption Effects on Velocity and Code Quality with
Claude Code Adopters" (proposal line 33). Can stay; the question form works whatever the result.

**Introduction: the motivation chain** (proposal section 1, lines 46-48), in this order:
1. Kamei et al. (2013): change size and diffusion predict defect-inducing commits; coding agents produce large changes.
   This links to the course and to the group assignment.
2. He et al. (MSR '26): 806 Cursor adopters vs matched controls; lines added about +281% in the first month, fading after
   about two months; warnings +30.3% and complexity +41.6% persist.
3. Why release engineers care: accumulated complexity slows integration, review and release (quality gates).
4. The gap: their adoptions are Jan 2024 to Mar 2025; tools and models changed fast; the authors call for replications.
   Open questions: does the cost hold for current agents, and do teams that guide their agent avoid it?
5. Method in one line: repository mining, static analysis metrics, causal panel analysis (difference-in-differences).

**The three research questions** (lines 53-60). Keep the wording exactly; the rulesets quote it.
- RQ1 replication: does the pattern hold, and how do effect sizes compare with Cursor?
- RQ2 configuration: do repos with more sophisticated configuration files show smaller increases in warnings and complexity?
- RQ3 model generation: do later model-release windows show smaller degradation, or gains lasting beyond two months?
- Keep the personal motivation for RQ2 (Firefox's CLAUDE.md importing AGENTS.md, restricting comments, requiring
  formatting and tests; industry experience of verbose, over-complex agent output) and for RQ3 (less of that output
  with recent models). It is the most original part of the framing.
- Keep the replication framing sentence (line 51): one factor varies (Cursor -> Claude Code adopters), the pipeline is
  kept; RQ2 and RQ3 extend on the same data.

**Related work** (section 4, line 73): He et al.; Agarwal et al. 2026 (same DiD design for autonomous agents, about +18%
warnings, about +39% complexity, adoption = first agent PR, does not isolate Claude Code); Chatlatanagulchai et al. 2025
(253 CLAUDE.md files, mostly build commands, implementation details and architecture notes; descriptive only).
Note: the RQ2 hand check is seeing the same thing (many files are overviews and command lists; about 40% are
/init-generated at adoption). That is a direct link to Chatlatanagulchai et al. worth one sentence.

**Bibliography:** `proposal.bib` has kamei2013, he2026, zenodo, agarwal2026, chatlatanagulchai2025.

## Must be updated or explained (the report must not silently contradict the proposal)

| Proposal said | What we did | Where it is decided |
|---|---|---|
| Sample about 300 adopters (line 67, by 1:3 = 1,200 repos) | 432 W1-W3 adopters with 3 lookalikes each (1,698 projects): 151 from the first 800 result pages, two W1/W2 top-ups, and optional W3 extras cut at the 2026-12-01 scan cutoff; all W1-W3 adopters used with window weights | dated notes 4, 6, 7, 8 (2026-11-20, -21) |
| "controls with agent configuration files or Claude commit trailers are excluded" (line 70) | Controls must never have had a CLAUDE.md (as the paper required for Cursor); other AI-use signs are not filtered, stated as a threat; the trailer re-check was parked (R1.5) | PROGRESS.MD repo selection rules; R1.5 |
| RQ2 features: length, headings, keyword mentions, check commands; "split by these features (e.g., with vs without quality instructions)" (line 64) | One test on instruction SIZE, in thirds (large vs small), with a combined warnings+complexity "golf total"; median split and an LLM-rated quality-instructions label (rubric v1, all adopters) as checks; keywords described only; headings dropped; hand check of 50 files kept | prereg/rq2_config_size.md; dated notes 10, 15 |
| "6 in TypeScript/Python, the original's largest languages" (line 67) | Any language, as in the paper (language only matters for matching); a check repeats every RQ on languages SonarQube Community analyses | PROGRESS.MD; dated note 11 |
| Outcomes "computed with the original replication package" (line 64) | Same SonarQube version, settings and metrics; own pipeline (native Windows); scan window 6 months before to 4 after adoption, not the paper's 20-month window | pipeline/scan_study.py; PROGRESS.MD |
| Matching per adoption month (implied by "following He et al.") | One pooled propensity model, matching within month; history from Jan 2024 | pipeline/match_lookalikes.py docstring |
| Feasibility: 906,848 files; about 22k eligible (line 67) | Count pass: 983,963 files; about 32k eligible across W1-W4 (95% 25k-39k), 151 in our main sample | results/count_pass_summary_800pages.txt |
| RQ3 windows "fixed in advance" | Yes, plus: W1 and W2 below 50 -> top-ups (now 91 / 125 / 216 adopters, all above the merge threshold of 50); trend check specified in dated note 4; W4 (later releases) not scanned for lack of time | prereg/rq3_windows.md; dated notes 3, 4, 13 |
| Plan: final report Nov 30-Dec 2 (table, line 87) | Scans to about Nov 26-28; report and presentation due Dec 14 (to confirm on onQ) | PROGRESS.MD |
| (not in proposal) | NEW: the original code's YYYYMM month encoding mislabels event time across New Year; static results unaffected, monthly ones affected; we use a true month counter | dated note 5; PROGRESS.MD Record |
| Stretch: panel GMM analysis | Not done (out of time) | - |
| (not in proposal) | NEW: RQ1 Figure 1 compares with Cursor months re-estimated with the month-counter fix (printed points within 1-3 points; professor: "close enough") | dated note 12 |

## Tone and style to keep
- First person singular ("I propose"), short paragraphs, numbers given with the paper's own values for comparison.
- IEEEtran conference format, 10pt, same as the proposal and the template (`report_template/assignment report/assignment.tex`).
