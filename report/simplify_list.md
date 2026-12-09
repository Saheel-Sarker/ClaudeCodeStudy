# Simplify list (proposed, nothing applied)

Version read: commit 959e602 (9 pages). Revert point for panel-2 fixes: tag `report-before-panel2-fixes`.
Goal: make it easier to read first, shorter second. Line numbers are report.tex lines at this commit.
`[voice]` = the author's own wording; the author said edits are fine, kept only to flag them.
Space is a rough guess in lines of one column (about 55 lines per column; a page is two columns).
Mark each item Y / N / change.

## A. Cut duplicated detail (biggest gain, lowest risk)
Each of these says something already said, or says it in a table beside it.

| # | Where | Change | Why | Space |
|---|---|---|---|---|
| A1 | 125 Adopters | Drop "983,963 files" and the 95% range; keep "about 32 thousand are eligible". Drop the last sentence ("All three questions use every adopter...") | Run 2: all three readers tripped on these numbers; the last sentence is said again in Sample | 3 |
| A2 | 128 Matched | Drop "As a check, I re-run the RQ1 tests without matched repositories whose default branch holds..." | Repeated in Checks table, Results/Checks and Threats | 3 |
| A3 | 137 Outcomes | Shorten "Two limits apply" (the language gap sentences), keep follow-up length and one sentence on languages | Language gap is told again in Threats (Measurement) | 3 |
| A4 | 224 Sample | Move the 69/5/2/2 breakdown and the "renamed repositories" aside to Appendix B; keep "78 left out, mostly (69) late adopters the scan did not reach" | Run 2: readers asked what the cutoff is; the aside is also in Threats | 4 |
| A5 | 236 Checks paragraph | Cut the three percentages (+147, +27, +59), keep the direction and the one change (lines added mixed) | The Checks table exists; text should only carry what changes the story | 2 |
| A6 | 255 Table 1 note | Cut "My reproduction ... within 0.01 percentage points" | Already in Reproducing | 1 |
| A7 | 332 Checks table | Drop the "Window mix of size groups" and "Trend over adoption month" rows | Both are in the text; they are not checks of a verdict | 2 |
| A8 | 297 RQ3 | Cut to one sentence: Co-Authored-By lines name the model on only 8-14% of commits, so windows blur (Table) | Table caption and text say the same | 2 |
| A9 | 352 "Do file size or model timing explain..." | Cut to two sentences (RQ2/RQ3 do not explain it; the checks do not change RQ1) | Repeats RQ2, RQ3 and Checks results | 4 |
| A10 | 395 Hints | Delete the paragraph, or one sentence ("no grouping showed later windows or longer files doing clearly better") | It ends "I read nothing into either" | 5 |
| A11 | 404 Threats, weaker matching | Shorten: point back to Data for the AUC numbers, keep the "slightly less active" sentence | AUC explained in Data now | 2 |
| A12 | 408 Threats, Measurement | Cut the Windows-laptop and pilot-rescan detail (it is in Appendix B), and the language-gap sentence | Longest paragraph in the report; already in Data and Appendix | 5 |
| A13 | 411 Threats, Sample and scope | Cut the last two sentences (newest releases, further analyses) | Both said in the Introduction and in Further Analyses | 3 |
| A14 | 94 Introduction | Cut the roadmap sentence ("Section X describes...") and fold the 3 contributions into one sentence | Contributions repeat the three RQs | 4 |

## B. Say it more plainly (clarity gain, little space)

| # | Where | Now | Proposed | Why |
|---|---|---|---|---|
| B1 | 259 RQ2 opening `[voice]` | One 90-word sentence with "(or the size of the file that's imported at most 1 level deep)", "0 to 78, 78 to 143, greater than 143" | Two sentences. Groups: "up to 78 lines, 79 to 143, over 143" (about 120 adopters each). Imports one level deep in the Method | Overlap at 78 and 143; run 1 and 2 both flagged it |
| B2 | 259 `[voice]` | "the large group actually had slightly higher costs" | "the large group had higher costs (warnings +34% against +16%), but the gap could be chance" | "slightly" is wrong for +34 vs +16; also reverses "with this many projects" |
| B3 | 265 | "This is supported, but still not clear, because my rule asks for both outcomes to be clear. The combined score alone is clear; I note that after seeing the results..." | "One check points the other way. Files rated as giving quality instructions rise less in both warnings and complexity (combined score +51% against +183%). Under my rule it is not clear, because both outcomes would need to be; the combined score alone is clear, which I noticed after seeing the results." | Readers read "supported" + "not clear" as a contradiction |
| B4 | 233 Speed | Long paragraph with figure referenced twice, month 4 clause, "probably too high" | Split in two: (1) how much more than Cursor and the rebound caution; (2) month by month, ending "the gain lasts, so the Cursor pattern does not hold" | Run 2 summaries all said "fades more slowly"; the verdict is "does not hold" |
| B5 | 295 RQ3 | Warnings, complexity, speed all in one paragraph | Split into three short paragraphs; say plainly "warnings equal, complexity higher, so overall no help" | Readers could not tell what "leans against" means in numbers |
| B6 | Table 1 | Column "Similar to Cursor?" Yes/No, higher; row label "Duplication" | "Gap from Cursor": "Could be chance" / "Higher"; row "Duplicated lines" | Footnote clashes with the text; label differs from Outcomes |
| B7 | 141 Method | One long paragraph | Break after "...gap between what happened and that prediction." and put the 100 vs 125 example first | Run 2 reader C: "put the example first" |
| B8 | 118-120 Reproducing | R 4.3.3, "four decimals printed", "89 months" story | Two sentences: all five numbers match to the printed decimals; the original code miscounts time across New Year (Dec to Jan = 89 months), I corrected it. Move the R version to Appendix B | Jargon for the first thing a reader meets |
| B9 | 92 Introduction `[voice]` | Opinion sentence about Claude Code vs Cursor | Keep, but cut "with models that regularly top coding benchmarks" or add a source; two reviewers called it unsupported | Unsourced claim |
| B10 | 80 Abstract `[voice]` | ~260 words, last third packs several hedged claims | Cut "(commits and lines added)", merge the closer-look sentence into: "A closer look, added after seeing these results, suggests the cost mostly comes from growing and unusual projects." | Reader A/C: abstract tail hard to follow; "rebound" unexplained, so say "a restart after a quiet spell" |
| B11 | 360 Further Analyses `[voice]` | "I tried eleven groupings... one may look clear by luck" | Add "like flipping a coin eleven times" or cut to "Because I tried many groupings, a clear result here may be chance" | Run 2: unexplained |

## C. Decide (not simplifying, but affects the length)

- C1: the commented-out "Changes from the Proposal" table (lines 164-185). It is not in the PDF. Delete it, or restore it if the course expects the section. Ask the instructor?
- C2: the `Opus 4.8` / `Fable 5` rows in Table 2. Keep, now explained in the note.
- C3: Appendix A "Hand check": cut the kappa-on-three-categories sentence (kappa 0.43) and the batch-redo detail. About 3 lines.

## Do not touch
Threats bullet on the months before adoption and the same-family rater limit; numbers behind each verdict; the verdict paragraph; the answer-key facts (key.md items 1-12).

## Totals
A about 43 lines, B about 8 lines (net), C about 3. That is about 54 lines, about 1 column, so about half a page. Section A alone gets back to 8 pages only if the layout allows; B and C help clarity more than space.
