# Exploration: why, and who differs (ADDED AFTER SEEING RESULTS)

Written 2026-12-04. Plan: dated note 21 (`prereg/addenda/2026-12-04_exploration_plan.md`), committed before any of
this ran; E5 was added to it, with its reason, before E5 ran. Each item ran once. The locked results
(`results/analysis/summary.md`) remain the main results; nothing here changes a verdict. The course instructor approved
going past the locked rules. Everything below is exploration: patterns worth testing, not proven causes.

Raw outputs: `explore.md`, `groups.csv`, `scores.csv`, `scores_step.csv`, `e5_no_jumps.md` (this folder) and
`results/analysis_posthoc/` (per-size checks, C-022 and C-023).
Scripts: `pipeline/explore_adopters.py`, `pipeline/r/explore.R`, `pipeline/r/explore_e5.R`,
`pipeline/r/posthoc_per_size.R`, `pipeline/r/posthoc_per_size_cursor.R`.

"Per line" below means per 1,000 lines of code. "Clear" means the 95% range excludes zero.

## The main story in five points

1. **Warnings mostly track code size** (C-022, C-023). Per line, warnings do not clearly change, for Claude Code (-8%)
   or for Cursor (+2%). The paper's warnings finding is largely about projects getting bigger.
2. **Complexity per line does rise**: +15% for Claude Code, +9% for Cursor, both clear. The tools cannot be told apart.
3. **The rise is concentrated in projects whose code size jumped** (E5). A third of adopters (36%) had their code
   grow or shrink by at least 1.5 times within months -1 to 3 of adoption; only 10.5% of lookalikes did over the same
   months. Without those adopters, size (+6%), warnings per line (-3%) and complexity per line (+4%) show no clear change.
   Reading: adoption often comes with a burst of bulk change (large new modules, rewrites, imported code or deletions),
   and that burst carries most of the measured cost. Projects that kept a steady size show little change.
   Caution: the jump itself is partly caused by adoption, so leaving those projects out is not a fair test of
   "the effect without jumps"; it only shows where the effect sits.
4. **How much Claude wrote does not clearly predict the cost** (E1, E2). Groups by share of Claude-signed commits
   overlap; the per-project score barely correlates with the share (0.10). Trailers can be turned off, so the share is
   a rough measure.
5. **Newer windows look more tangled per line, not less** (E4b, E4c). With the blur reduced (tighter windows),
   complexity per line goes W1 +2%, W2 +11%, W3 +19%, while warnings per line go +3%, -10%, -16%. No step is clear.
   Grouping by the model actually named in commits (E4a) shows no difference (both about +21%).

6. **For ongoing coding projects, quality per line does not change** (E6). Keeping only active projects with real
   code (169 of 354): warnings per line -1%, complexity per line +3%, neither clear; the speed boost fades by months
   2-3, as with Cursor. The large effects come largely from small, dormant or non-code projects.

## Details

### E1. How much Claude wrote
Share of commits in months 0-3 with a Claude trailer; light/heavy split at 17%.

| Group | Adopters | Lines added | Warnings per line | Complexity per line |
|---|---|---|---|---|
| none (0%) | 162 | +170% | -2% | +12% (not clear) |
| light | 96 | +131% | -6% | +7% (not clear) |
| heavy | 95 | +109% | -6% | +23% (not clear) |

### E2. One score per adopter
Complexity per line in months 0-3, actual against the model's prediction without Claude Code. 264 scored (59 with
under 1,000 lines before adoption left out; 31 could not be predicted). Median -2%; half of projects between -8% and
+7%. A few scores are extreme (+1,811%, +21,545%); these come from one-off events (for example complexity going from
52 to 113,168 in one month, likely a bundled or generated file), so single scores are not trustworthy.

### E3. Best and worst 10 (by E2 score)
- 7 of the best 10 and 7 of the worst 10 had a code-size jump (26% of the middle 80% did).
- Their CLAUDE.md files look alike. Mentions of tests: best 8, worst 7. Linting or formatting: best 7, worst 6.
  Type checks: best 2, worst 2. Code review or PRs: best 2, worst 0. (Keyword search, checked by eye.)
- Claude share: best 10 average about 20%, worst 10 about 32%; small groups, not a finding.
- Reading: what the instruction file asks for does not separate the best from the worst; the size jump does.

### E4. Refinements
| Check | Groups | Complexity per line | Warnings per line |
|---|---|---|---|
| E4a model used | 4.5 or earlier (31) / 4.6 or later (109) | +21% / +21% | -1% / -13% |
| E4b tighter windows | W1 59 / W2 42 / W3 69 | +2% / +11% / +19% | +3% / -10% / -16% |
| E4c RQ2 size groups | small 121 / medium 115 / large 118 | +4% / +26% (clear) / +16% | -12% (clear) / -4% / +2% |
| E4c RQ3 windows | W1 89 / W2 122 / W3 143 | +3% / +26% (clear) / +15% | +6% / -4% / -13% |

RQ2 per line: still no sign that longer instruction files help.

### E5. Without adopters whose code size jumped
120 of 354 adopters left out. 234 remain.

| Outcome | Effect |
|---|---|
| Project size | +6.1% [-7.2, +21.4] |
| Warnings per line | -2.6% [-8.2, +3.3] |
| Complexity per line | +4.4% [-1.6, +10.8] |

Jump rate over months -1 to 3: adopters 36.2% (of 334 with values), lookalikes 10.5% (of 932).

### E6. Ongoing coding projects only (asked by the author: leave out projects that use GitHub like a drive)
Kept adopters judged before adoption: a programming language, at least 1,000 lines of code at month -1, and commits in
at least 3 of the 6 months before. 169 of 354 kept (left out: not a code language 20; under 1,000 lines 85; inactive
121; a project can fail several). Lookalikes not filtered. Main model, weighted.

| Outcome | Effect | Months before adoption |
|---|---|---|
| Lines added | +71% [+28, +130]; month 0 +274%, month 1 +63%, months 2-3 +44% (not clear) | 1 of 5 off zero |
| Warnings, total | +18% [+4, +33] | 4 of 5 off zero, rising |
| Complexity, total | +24% [+6, +44] | 5 of 5 off zero, rising |
| Project size | +19% [+2, +38] | 4 of 5 off zero, rising |
| Warnings per line | -1% [-7, +5] | flat |
| Complexity per line | +3% [-3, +9] | flat |

Reading:
- For ongoing projects, the speed boost looks like Cursor's: big in the first month, fading by months 2-3.
- Totals were already rising before adoption (complexity from -32% at month -6 to -6% at month -2): these active
  projects were growing faster than their lookalikes anyway, so the total effects after adoption are not trustworthy here.
- Per line, nothing changes: warnings -1%, complexity +3%, both flat before and after.
- Size jumps still happen more often than among lookalikes (32.5% against 12.5%).
- So for ongoing coding projects there is no sign that code quality per line gets worse. The large effects in the
  full sample come largely from small, dormant or non-code projects.

### E7. E1, E4a and E4c on the ongoing coding projects (E6's 169 adopters)
Output: `e7/explore.md`, `e7/groups.csv`. Per line = per 1,000 lines of code. The light/heavy split is recomputed in
this group (median of non-zero shares: 8%). Groups under 50 adopters are description only.

| Check | Groups | Complexity per line | Warnings per line |
|---|---|---|---|
| E1 how much Claude wrote | none 69 / light 50 / heavy 49 | -0% / -3% / **+15% [+0.0, +32]** | +3% / -4% / +1% |
| E4a model used | 4.5 or earlier 17 (description only) / 4.6 or later 48 | +33% / -0% | +12% / -7% |
| E4c RQ3 windows | W1 52 / W2 55 / W3 62 | +6% / +5% / +2% | +5% / -3% / -2% |
| E4c RQ2 size groups | small 58 / medium 55 / large 56 | +2% / +4% / +6% | +1% / +4% / -6% |

Reading:
- Windows: flat and alike. For ongoing projects, adopting in a newer window shows no difference.
- Model used: projects mostly on 4.6 or later show no change per line; the 17 on 4.5 or earlier show +33%. The
  only hint in the whole exploration that newer models do better, but 17 projects is too few to rely on.
- How much Claude wrote: only the heavy group (Claude signed over 8% of commits) shows a rise in complexity per line,
  right at the edge of clear (lower end 0.0). A hint that the cost, where there is one, comes with heavy agent use.
- Instruction-file size: still nothing.

## For the report (one paragraph is enough)
Suggested: "Exploratory analyses added after seeing the results suggest that the quality cost is mostly a cost of
growth and of bursts: warnings rise in step with code size (for Cursor as well), complexity per line rises modestly,
and most of the rise sits in the third of adopters whose code base jumped in size around adoption, three times the
rate among lookalikes. What the instruction file asks for, and how much of the code Claude signed, did not separate
projects that fared well from those that fared badly."

## Limits of this exploration
- All of it was added after seeing the results; several groupings were tried, so one clear result among them could be
  chance.
- Per-project scores are noisy; they were used only to pick cases.
- The trailer share undercounts Claude use (signatures can be turned off).
- The jump rule (1.5 times) was chosen after seeing the outliers.
