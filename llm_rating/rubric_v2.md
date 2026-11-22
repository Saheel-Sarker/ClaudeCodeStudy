# Rating rubric v2 (locked 2026-11-22; replaces rubric.md for the final ratings)

**Question:** does the file tell the AI how to write or check code so it is correct and maintainable?

- **Yes:** at least one clear instruction the AI must follow while coding, either:
  - a **check** to run (tests, lint, format, type check, build), or
  - a **coding rule**, general ("keep functions small") or project-specific ("register new services in both DI
    containers", "never store coordinates as raw strings", "follow this handler pattern").
- **Partly:** quality is mentioned but nothing the AI could clearly act on:
  - check commands or tools listed but not tied to "do this" ("we use Jest", a bare command list);
  - vague advice only ("write clean code");
  - restriction-only ("never run the formatter").
- **No:** nothing about how to write or check code:
  - project description, setup or run commands, architecture, progress notes;
  - process or git rules only (branch names, "make a plan first", commit format);
  - documentation-only repos whose rules are about text, not code ("keep README in sync").

Tie-breakers: if unsure between two levels, pick the lower one. Judge only what is written.

Separately, "useful context" = the file gives architecture, or existing code and helpers the AI should reuse
(true/false). Unchanged from v1.

## The files
`files.json` in this folder: 50 items `{"id", "repo", "parts": [{"path", "text"}]}`. `parts[0]` is the CLAUDE.md;
further parts are files it imports with `@`. Judge all parts together.
