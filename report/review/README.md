# Report review panel

A fixed panel of fresh-context agents checks whether the report can be understood by an outsider.
Run it after each editing pass and before submission and slides. Not on a timer: the text only
changes when we edit it.

## Panel
- 3 readers, one persona each (see `readers.md`). Each sees ONLY `report/report.tex` text.
  Each writes (1) a summary of the study and (2) a ranked list of confusing spots.
- 2 judges (see `judge.md`). Each sees ONLY `key.md` and the three summaries, and scores every key
  item for every summary. Judges do not see the report or the confusion lists.
- `key.md`: the answer key, written from `results/` and the paper summary, NOT from the report.
  Owned by the main session's facts; this session only stores it. Do not edit it to fit the report.

## Rules for the agents (author's instruction, 2026-12-09)
- Readers and judges are read-only: they report, they never edit report.tex or any other file.
  Every reader prompt says "do not edit anything"; keep it that way.
- Their findings are stored, not acted on: write each run to `findings/<date>_<report commit>.md`.
- Fixes happen only when the author approves them; they go to `report/edit_list.md` first.
- Track repeats in `recurring.md`: a finding flagged by 2+ readers is "consistent"; flagged again in a
  later run on the same report commit it is "recurring". Update the counts on every run.
  Consistent or recurring findings are the first ones to raise with the author.

## How to read the results
- Confusing spot flagged by 2+ readers: fix it. Flagged by 1: look, may be that persona's quirk.
- Key item all three readers get right: the report communicates it. All three wrong or missing: gap.
- The two judges should agree within one grade per item. A bigger gap means a vague key item or a
  vague summary; a person looks.
- Same panel each run, so scores compare across passes. Log each run in `log.md`.

## Limits
Agents share a model family and some blind spots, and can fill gaps from training data. Agreement is
evidence, not proof. One real human reader (a classmate) should still read it once.

## Steps to run
1. Compile text: reader agents read `report/report.tex` directly (ignore LaTeX markup).
2. Start the 3 readers in parallel with the prompts in `readers.md`.
3. Start the 2 judges in parallel with `judge.md`, passing `key.md` and the 3 summaries.
4. Triage with the author; add accepted fixes to `report/edit_list.md`; append a row to `log.md`.
