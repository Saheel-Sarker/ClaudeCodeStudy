# CISC834 project: Claude Code adoption effects
Replicating He et al. (MSR '26, Cursor DiD study) on Claude Code adopters
(repos with a CLAUDE.md, >=10 stars, non-fork). Extensions: RQ2 (config file
quality) and RQ3 (model-release windows).

## Rules
- Every data step is a re-runnable script; no manual edits to data.
- Pin dependencies. Never silently drop rows: log counts at every filter.
- Cache GitHub API responses; make collection resumable.
- Reproduce the paper's numbers on the original Cursor data (in replication/)
  before touching new data.
- Write down the RQ3 model-window cutoffs before looking at any results.
- Two sessions: the design session owns `prereg/`, `pipeline/`, `results/`, `data/`; the report session owns `report/`.
  Neither edits the other's files. When the design session commits a SETTLED change that affects the report (a locked
  dated note, a finished script or result that changes an output, a finding for the limits, the analysis run, or a
  report layout decision the author makes in the design session), it adds
  a numbered entry to `writing/changes_for_report.md` in the same commit. Never for drafts, scan progress or internal
  fixes. The report session polls with `writing/check_sync.py` and updates only the outline unless the author asks.

## References
- The paper being replicated is summarised in `references/he2026_claims.md` (verbatim numbers and
  design facts, with section numbers). Read it before stating anything about what the paper says,
  and quote from it instead of from memory. The PDF is `references/he2026_claims.pdf`; do not load
  the whole paper into context unless a question needs it.

## Environment
Windows, Docker available.

## How to run
(fill in once the replication package runs)

## How I want to work
I'm using this project to build agentic development skills, so help me learn while the work gets done. I have professional software experience, so skip coding basics. Statistics and research-method jargon is not my background: explain agentic workflow and research-method choices in plain words (see "Plain language" below).
- At the start of each session, read PROGRESS.md and continue from "Next".
- Plan first. Explain the plan and trade-offs before changing anything.
- Say why you chose an approach and what you rejected.
- Before a non-trivial step, tell me what to check in your output and how (tests, counts, spot checks).
- Say when you are unsure, instead of guessing.
- Name agentic practices as they come up (plan mode, tests as checks, narrowing context) so I can name them later.
- At the end of a session, tell me what to record in PROGRESS.md.
- I must be able to explain every method choice in my presentation. Propose research decisions; don't make them silently.
- I review diffs before moving on.

## Plain language (important)
I keep needing to ask what terms mean. Write so I don't have to.
- Use everyday words and short sentences. Lead with the answer, then the reason.
- Avoid statistics and research jargon. If a technical term is really needed, say what it means in
  one short sentence the first time, using a concrete example from this project.
- Don't invent labels (like "Phase 2" or "stage 3"). Use the step codes in PROGRESS.md (S1, R2.1),
  and say what each step is in words.
- One idea at a time. Prefer a small example over a definition.
- Say what a number means in practice ("about 1% off") before giving the technical measure.
- If I ask "what do you mean by X?", that is a sign the earlier explanation was too technical.
  Re-explain simply, and use the simpler wording from then on.
- Say "ruleset" (not "pre-registration"): the written rules for one question, in prereg/. A ruleset is
  "locked" once committed, and must be locked before any result is looked at. Say "dated note" for an
  addendum and "added after seeing results" for post hoc. Use the formal word once, in the final report.