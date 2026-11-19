# RQ2 ruleset (pre-registration): instruction-file size

Status: DRAFT until committed. Once committed, this file is never edited; any change is a dated addendum
in `prereg/addenda/` (same procedure as `prereg/rq3_windows.md`, section 9).
Project: CISC 834, Claude Code adoption effects (replication of He et al., MSR '26).
Written 2026-11-18. This is step R2.1 in PROGRESS.md. One test, on size, with keywords only described, was
chosen by the author on 2026-11-18. The four judgment calls first marked REVIEW were all confirmed by the author on 2026-11-18
(marked "Confirmed" below).

## 1. What RQ2 asks
Do repositories with more sophisticated AI configuration files show smaller growth in static analysis
warnings and cognitive complexity after adopting Claude Code? (Wording from the proposal.)
This file uses instruction SIZE as the measure of sophistication. It is simple and objective. It is a rough
stand-in, and section 8 says where it can mislead.

## 2. What had and had not been seen when this was written
- Seen: in the feasibility sample, 9 eligible adopters had files of 5 to 557 lines (median 71) and 7 of the
  9 mentioned tests, linting or complexity (proposal, Feasibility section). The count pass showed that very
  many CLAUDE.md files are 8 to 11 bytes long, probably the text "@AGENTS.md" (not checked).
- Not seen: any Claude Code outcome (commits, lines added, warnings, complexity, duplication) for any
  repository. None has been computed.

## 3. Where these rules come from
RQ2 is not in He et al., so none of these rules come from the paper. They are the author's reading of the
proposal, choosing the simplest option each time. Considered and NOT used: a count of headings (arbitrary,
and it moves with length), file revision activity (happens after adoption, so it is mixed up with the
outcomes), and splitting on several features at once (too many ways to look for a result). A second, separate test on
the keyword score was also considered and not used; it can be added by a dated addendum before outcomes
exist, or reported as added after seeing results afterward. A finer split (three or more groups, to look at a
trend) was also considered and not used, because smaller groups give less certain results; it can be added the
same way if the final sample is large enough for at least 50 treated repositories per group.

## 4. The measure: instruction size
- Size = number of lines of the combined text: the repository's shallowest CLAUDE.md, plus any file that
  CLAUDE.md imports with `@`, ONE level deep only, all read as of the adoption commit (the first commit that
  touches the file, the same adoption date as RQ1 and RQ3). Confirmed by the author 2026-11-18: the adoption commit, not 30 days later,
  so edits made after seeing the project change do not leak in.
- An import that points to a missing file counts as zero lines and is flagged.
- Pointer-only file: its own text has at most 5 lines and contains an `@` import. Pointer-only files are
  counted and reported separately.

## 5. Groups
- Two groups: "shorter" and "longer", split at the median size among the treated repositories in the final
  RQ1 analysis panel (after filters and matching). A repository exactly at the median goes to "shorter".
  Confirmed by the author 2026-11-18: a median split, two groups.
- The split is computed once, from sizes only, before any group's outcome is estimated.
- Each group needs at least 50 treated repositories. Confirmed by the author 2026-11-18: same threshold as the RQ3 merge rule, a judgment call chosen to keep a decent sample in each group. If a group
  has fewer, RQ2 is reported as a description only: both groups' estimates are shown and no verdict is given.

## 6. Estimation and decision rule
Same estimator and specification as RQ1 (Borusyak et al. imputation), fitted separately for each group.
Outcomes: the static effect on static analysis warnings and on cognitive complexity, reported as
exp(beta) - 1 with 95% CIs. Nothing else is tested.
- **Supported:** the longer group's point estimate is below the shorter group's for BOTH outcomes.
- **Strongly supported:** also, the 95% CI of the gap (longer minus shorter) excludes zero for both outcomes.
  The CI uses sqrt(SE_longer^2 + SE_shorter^2). It is approximate and descriptive, because the matched controls
  of the two groups can overlap. Confirmed by the author 2026-11-18: same shape as the RQ3 rule.
- Anything else is reported as not supported, or as "cannot be told apart" when the CI includes zero.
  A result that fails these rules is reported as such, not reinterpreted.

## 7. Descriptive extras (no tests, no verdicts)
1. Per group, the average keyword score and the share of files with a score of at least 1. A file's keyword
   score is how many of five topics it mentions (0 to 5), using a fixed word list from `Feasibility.py`:
   tests (test, tests, pytest, jest, vitest); linting or formatting (lint, linting, eslint, prettier, ruff,
   flake8); type checking (mypy, typecheck, type-check); coverage; complexity. Scored on the same combined text
   as instruction size. The score is never used to form the groups.
2. How closely instruction size tracks project size (lines of code at adoption) among treated repositories,
   reported before any outcome is estimated. If they track closely, the report says the groups partly separate
   bigger from smaller projects.
3. Counts of pointer-only files and of files flagged as auto-generated, and the median and range of
   instruction size in each group, so the size contrast between the groups is stated in numbers.
4. Hand check (step R2.3): about 50 files chosen at random, including some pointer-only ones. We report how
   well size and the word list agree with a human judgment of "gives quality instructions". No rule is changed
   after outcomes exist. If size agrees with the human judgment clearly worse than the keyword score does, or if
   size tracks project size almost perfectly (item 2), the main split may be switched to the keyword score, or a
   second test added, but only by an addendum made before outcomes exist.

## 8. Known limitations
- Results are associations, not effects of instructions.
- Size is not quality. A long file can be mostly project description, and a short file can be strict.
- Size can track project size or age, and `/init` writes longer files for bigger codebases.
- Auto-generated files are flagged but not excluded.
- Files can change after adoption. We measure only the version in the adoption commit, so a project that starts
  with a stub and later writes detailed rules is counted as "shorter". This blurs the groups and probably pushes
  results toward "cannot be told apart". We chose it because a later version could be shaped by the outcomes, and because deciding when a stub has
  become the "real" version cannot be done reliably.
- Only one level of imports is followed. Plain-text pointers ("see AGENTS.md") and symlinks are not followed
  (symlinks not yet checked). AGENTS.md is also read by other AI tools.
- The feasibility sample was tiny, so the shape of the size distribution is unknown. RQ2 is the extension most
  likely to end as "cannot be told apart".

## 9. Changes after commit
Any change (a rule, a threshold) is a dated addendum committed before the outcomes it affects exist. A change
made after outcomes exist is labelled **added after seeing results** (post hoc) in the report and not presented as locked in advance.
