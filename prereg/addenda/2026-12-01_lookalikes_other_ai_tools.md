# Dated note 19 (2026-12-01): a check without lookalikes that show other AI coding tools

Applies to the main tests (RQ1) and is a check only. Written before any outcome exists: no commits, lines added,
warnings, complexity or duplication value has been computed or looked at for any Claude Code repository. Seen when
writing: pipeline/match_lookalikes.py only. Decided by the author on 2026-12-01.

## What was found
Lookalikes were excluded only if they ever had a CLAUDE.md (pipeline/match_lookalikes.py, change 2), matching He et
al.'s "never adopted Cursor". The proposal's extra filter (other agent config files, Claude commit trailers) was not
built. So some lookalikes may use other AI coding tools. He et al. kept such repositories and re-ran their analysis on
subsets without them (Section 3.5).

## Rule
- Main tests: unchanged, with every lookalike, as in the paper.
- Check: for each lookalike in the analysis, one GitHub call reads the file list of the default branch as it is on
  the day the check runs. A lookalike is flagged if any of these exist: `AGENTS.md`, `GEMINI.md`, `.cursorrules`,
  `.cursor/rules/`, `.windsurfrules`, `.clinerules`, `.github/copilot-instructions.md`.
- The main RQ1 tests are run again without flagged lookalikes. An adopter left with no lookalike drops out of the check
  only.
- The report gives the number flagged, and both results side by side. The main result stays the one with every
  lookalike.
- The flag list is collected and saved before the analysis is run.

## Why
Lookalikes that use other AI tools make the two groups more alike, which can hide an effect but not create one. The
check shows whether that matters, following the paper's own subset checks. Re-choosing lookalikes is not possible
(they are already scanned). Only the current file list is read: checking each month's history or commit trailers would
cost many more API calls, and a file present today is the clearest sign of use. A tool used and later removed is
missed; the report says so.

## Changes after commit
- 2026-12-01, same day, before any result: citation corrected. He et al. raise other AI tools in Section 3.5 and run
  the check in Section 4.3 (Figure 4, row 3). Their check splits the adopters (Cursor and other tools vs Cursor only,
  each with its own matched controls) and finds the other tools weaken the effect "only by a small margin". This note
  checks the lookalikes instead: the same question from the other side. The report says so. The rule above is
  unchanged.
