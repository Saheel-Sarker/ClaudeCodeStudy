# Rating rubric (same rules the human rater used in round 2)

Judge one thing per file: does it give the AI **quality instructions**?

- **Yes:** clear rules about code quality the AI should follow. For example: run tests before finishing, run the linter or
  type checker, keep functions small, a coding style to follow, don't add untested code.
- **Partly:** some quality guidance, but thin or vague ("write clean code"), or mostly buried in project description.
- **No:** no quality guidance. Only a project description, setup commands, or a pointer to another file.

Settled rules:
- Says to run checks (tests, lint, format, type check), e.g. a "Before committing: run X" list: **Yes**.
- States the project's coding conventions (style settings, type checking, "follow pattern X", "reuse helper Y"), even if
  worded as description: **Yes**.
- Only lists check commands (test, lint, typecheck) without saying to use them: **Partly**. Only names tools ("we use
  Jest"): **Partly**.
- Only rule is a restriction like "never run formatting commands": **Partly**.
- Only run/build/setup commands, architecture or project overview: **No** (tick "useful context" if it helps the AI find
  and reuse code).
- One clear rule is enough for Yes. Partly can be rare.

Separately from the rating, "useful context" = the file gives architecture, or existing code and helpers the AI should
reuse instead of rewriting (true/false).

## The files
`files.json` in this folder: a list of 50 items, each `{"id": "F01", "repo": "owner/name", "parts": [{"path": ..., "text": ...}]}`.
`parts[0]` is the CLAUDE.md; any further parts are files it imports with `@`. Judge all parts of an item together.
