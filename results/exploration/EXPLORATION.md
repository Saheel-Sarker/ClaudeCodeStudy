# Exploration: why, and who differs (ALL ADDED AFTER SEEING RESULTS)

> **Read this first.** Everything in this file was planned and run AFTER the locked analysis (C-018) had been seen.
> None of it is a locked test, none of it changes a verdict, and the locked results stay the main results.
> The course instructor approved exploring past the locked rules. Each item was listed in dated note 21
> (`prereg/addenda/2026-12-04_exploration_plan.md`) before it ran, and each ran once; items E5 to E7 were added to that
> note as the exploration went on, each with its reason. Many slices were tried (list below), so any single "clear"
> result here may be chance. Treat everything as leads for future work, not findings.

Written 2026-12-04 (design session). Change-log entries: C-022 to C-027.
"Per line" means per 1,000 lines of code. "Clear" means the 95% range excludes zero.

## Everything we tried (in order)
| ID | What | Projects | Entry |
|---|---|---|---|
| P1 | Per-line measures, main RQ1 model | all 354 | C-022 |
| P2 | Same on the authors' Cursor data | Cursor panel | C-023 |
| E1 | By share of Claude-signed commits | all 354 | C-024 |
| E2 | One score per adopter | 264 of 354 | C-024 |
| E3 | Best and worst 10 compared | 20 | C-024 |
| E4a | By model named in commits | 140 with a model named | C-024 |
| E4b | Tighter RQ3 windows | 170 | C-024 |
| E4c | RQ2 size groups and RQ3 windows, per line | all 354 | C-024 |
| E5 | Without adopters whose code size jumped | 234 | C-024 |
| E6 | Ongoing coding projects only | 169 | C-025 |
| E7 | E1, E4a, E4c on the ongoing projects | 169 | C-026 |

Scripts: `pipeline/r/posthoc_per_size.R`, `posthoc_per_size_cursor.R`, `explore.R`, `explore_e5.R`, `explore_e6.R`,
`explore_e7.R`, `pipeline/explore_adopters.py`. Raw outputs: this folder and `results/analysis_posthoc/`.

## The story in five points (strongest first)
1. **For ongoing coding projects, quality per line does not change** (E6). Keeping only adopters that, before
   adoption, had real code, a programming language and steady activity (169 of 354): warnings per line -1%,
   complexity per line +3%, neither clear, flat before and after. Their speed boost is large in month 0 and fades by
   months 2-3, as with Cursor. The large effects in the full sample appear to come largely from small, dormant or
   non-code projects (inferred: the left-out projects were not run on their own). (Their totals were already rising before adoption, so totals are not used for this group.)
2. **Warnings mostly track code size** (P1, P2), for Claude Code (-8% per line, not clear) and for Cursor (+2%, not
   clear). The paper's warnings finding is largely about projects getting bigger.
3. **Complexity per line rises in the full sample** (+15% Claude Code, +9% Cursor, both clear; the tools cannot be told
   apart), but it sits mainly in projects whose code size jumped around adoption (E5: 36% of adopters against 10.5% of
   lookalikes) and mostly vanishes for ongoing projects (E6).
4. **Newer models do not look better, in any slice** (E4a, E4b, E4c, E7). The only hint the other way rests on 17
   projects (E7). The windows overlap in the models actually used, and groups are small.
5. **Instruction-file size and content do not separate good from bad outcomes** (E3, E4c, E7). Where a cost appears in
   ongoing projects, it is with heavy agent use (E7: complexity per line +15%, at the edge of clear).

## Possible explanations (reasoning only, not tested)
- For ongoing projects there was no per-line cost to reduce, so better models or instructions had nothing to improve.
- Static analysis measures style and structure; newer models mainly improved at finishing harder tasks correctly.
- Better tools let people attempt harder changes, which carry more logic per line.
- A person reviews and accepts every change, so review habits shape the kept code more than the model does.
- Instruction files mostly ask for tests and linting that projects already enforce, rarely for what SonarQube counts;
  length measures effort, not usefulness.
- The design only sees large differences (overlapping windows, 50-140 projects per group).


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

## For the report
The report session should review this whole file itself, check every number against the outputs listed above, and
reword freely; the wording below is a starting point, not settled text.
Placement (author's decision, C-028): its own section, titled so the status is obvious (for example "Exploratory
analyses, added after seeing the results"), after the locked results and before the discussion. About one page at most.
Must say: added after seeing the results; approved by the instructor; planned in a dated note before running and run
once; many slices tried, so single results may be chance; leads for future work, not findings.
Must not: change or soften any locked verdict; put exploratory numbers in the main results tables or the abstract as
findings; call a hint a result.
Suggested core paragraph: "Exploratory analyses added after seeing the results suggest that much of the measured quality
cost reflects growth and unusual projects. Warnings rose in step with code size, for Cursor as well. Among the 169
adopters that were ongoing coding projects before adoption, warnings and complexity per line of code did not change, and
the speed gain faded within three months, as with Cursor; the larger effects appear to come mainly from small, dormant or non-code
projects, many of which jumped in size around adoption. No slice showed newer models or longer instruction files doing
clearly better. Because these analyses were chosen after seeing the results and several were tried, they are leads for
future work rather than findings."
Future work it points to: lock the "ongoing project" rule in advance and test it on new data; measure correctness
(tests, reverts, reopened bugs) beside static analysis; compare model windows that do not overlap; score instruction
files on what they ask for, not length.


## Limits of this exploration
- All of it was added after seeing the results; several groupings were tried, so one clear result among them could be
  chance.
- Per-project scores are noisy; they were used only to pick cases.
- The trailer share undercounts Claude use (signatures can be turned off).
- The jump rule (1.5 times) was chosen after seeing the outliers.
- Only adopters were filtered in E6 and E7; their lookalikes were not, so the comparison is not fully like-for-like.
- E6's rule (language, 1,000 lines, 3 active months) was set by the author after seeing the results, though it uses
  only what projects looked like before adoption.
