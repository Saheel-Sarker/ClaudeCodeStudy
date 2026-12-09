# Edit list

Collect changes here, then make them all in one pass so voice and message fit together.
Nothing below is applied to report.tex until I say "do the pass".

## My changes
1. Voice: the report should sound like me and how I would put things.
2. Introduction, first paragraph: agents promise more than speed (speed, baseline quality,
   cognitive offloading and so on).
3. Theme to carry through: models get better, but where does an engineer still fit and matter,
   if they still do? (longevity, maintainability, scalability, quality)
4. Introduction: add a short preamble on why Claude Code. My view: Anthropic is the leading company
   in AI coding agents, with models that consistently land on top of benchmarks.
   - Needs for the pass: either a dated outside source for "leading / top of benchmarks", or word it
     as my own view. Also give the practical reason: adoption is visible in a repository
     (CLAUDE.md, Co-Authored-By lines).
   - Also say it is my take that Claude is better than Cursor.
     Needs for the pass: word it as my view and the motivation, not a finding. The study does not
     compare the two head to head (different years and models), and Cursor can itself run Claude
     models, so say "Claude Code" (the agent) rather than "Claude".
5. Say that the CLAUDE.md size question is also a small window into how sophisticated people are at
   building AI into their development: how well prepared they are to guide an agent may affect what
   it produces. It cannot explain everything.
   - Needs for the pass: keep it "a small window". Longer files did not come with smaller costs, and
     54% start with the line /init writes, so length partly reflects the tool, not the person.
     Settle together with C.

6. Approach, RQ1 / RQ2 / RQ3: write them more nicely and simply. (Draft shown in chat 2026-12-08:
   open with the question in plain words, then short bullets for the rules.)
7. Approach, B Data, Outcomes: organise better and italicise the key words (warnings, complexity,
   lines added, ...). (Draft shown in chat: grouped into speed and quality, then limits.)

8. Results, make it lighter (agreed from Claude's review, 2026-12-08):
   a. Move most of the second Sample paragraph (matched counts, weights, empty scans) to the appendix.
   b. Say the checks once: keep the checks table; mention a check in the text only where it disagrees.
   c. Say once what "supported" means in RQ2 and RQ3 (larger files / later adopters had smaller costs).
   d. RQ1: say up front that +138.6% lines added is probably too high (quiet spell before adoption).
   e. RQ3: shorten the Co-Authored-By discussion to about two sentences; the table carries the detail.
   f. Fewer numbers in the text where a table or figure already shows them.
   g. Split the "months before adoption" paragraph (replaces d's wording):
      RQ1 keeps this: "One caution: adopters wrote less than expected three and four months before
      adopting, so part of the jump may be a rebound, and +138.6% is probably too high. Warnings were
      also already drifting up (Section~\ref{sec:threats})."
      Move the month-by-month numbers and the note on how the test differs from the original's into
      Threats, "Cause and effect", merged with the sentence about the dip that is already there.

9. Results, RQ2: name each group beside its number. "In the small group warnings rise by 16.0%, in
   the medium group by 28.5% and in the large group by 34.2%. Complexity rises by 32.3%, 64.9% and
   61.7% in the same three groups." Check RQ3's numbers for the same problem.
   Also for RQ2 Results: say "CLAUDE.md size" instead of explaining it is not project size; make
   "share rated Yes" clear; make "not supported" / "not clear" clear. Draft in
   report/drafts_results.md. Same labels in RQ3 (see 8c).
   DONE 2026-12-09: the RQ2 Results text is now in report.tex RQ3 and RQ1 done too (also 8b, 8c, 8d, 8e, 8g). 8a done (Sample trimmed, details in new Appendix B) and H done (weights explained). Still open: 8f and the checks table wording.
10. Results RQ1, RQ2 and RQ3: one plain-language pass over all three. Where a check or label first
    appears, say in everyday words what it is, e.g. "median split" becomes "two halves, shorter and
    longer files". Watch for: median split, analysed-languages check, language-model label, window
    mix, trend check, "supported" / "not clear". Do not leave a term a reader must look up.

Done by me on Overleaf: the opening now names speed, quality and handing off (item 2).

## Raised by Claude, not decided yet
- A. Related Work: "analyzed 253 ... files and find" should be "found".
- B. Research Questions: "an Agent" to "an agent"; "Claude Model(s)" to "Claude models".
- C. RQ2 no longer says that "sophisticated" is measured by instruction file size.
- D. "JIT group project" may be unclear to a reader outside the course.
- E. Changes table: the look at adopters whose results diverge says "Not done", but the further
     analyses partly did it.
- F. Future Work: the stretch-goal sentence could move to the changes table.

- G. Small slips in the new intro: "cognitive skill" (cognitive work?), "by code checking tool"
     (by a ...), "accumulated complexity make" (makes), "Newer more advanced" (Newer, more advanced).
- H. The sentence saying RQ1 weights adopters back to each window's share was removed, but Results
     and the discussion still mention "weights".
- E and F no longer apply while the changes table is commented out. Check whether the course
  expects changes from the proposal to be listed.

## From the full read-through (2026-12-09)
Still to apply from earlier: Approach RQ1/RQ2/RQ3 and Outcomes drafts (report/drafts_approach.md),
Intro preamble (items 4 and 5), slips A, B, D, G, and C (link "sophisticated" to file length).
New:
- I. Spelling: pick American throughout (analyze, neighbor, labeled); currently mixed with analyse,
     neighbouring, labelled.
- J. Further Analyses, "Growth or worse code?": "size is accounted for twice here" is confusing;
     explain in one plain sentence or drop.
- K. Data, Adopters: "every window" is used before windows are defined (Method); add a pointer.
- L. Abstract: add one sentence on the engineer question and one on why Claude Code.
- M. Title: "Velocity" vs "speed" everywhere else.
- N. Appendix A quotes 41/65/88% (hand ratings) while RQ2 quotes 52/71/86% (model ratings); label them.
- O. Page budget: at 8 pages now; check after the pass and trim if it spills onto 9.

## Fresh-eyes read (2026-12-09): themes for the final pass
A reader with no project knowledge summarised the study correctly but could not follow how projects
were compared or how verdicts are decided. Eight themes (40 spots); fix in one pass with I to O above.
- P1. Verdict words (holds, mixed, leans against, clear, not clear, similar to Cursor): add a short
      plain-words key at the start of Method, one line per label ("clear" = too big to be luck;
      "holds" = the Cursor pattern is found); reuse the same phrasing in Results. Labels unchanged.
- P2. Method jargon (difference-in-differences, propensity score, 95% range, log formula, "varies one
      factor"): plain version first, name second. Keep difference-in-differences named.
- P3. Numbers need a baseline: "than expected without Claude Code"; explain "nine times the expected
      level" vs the +138.6% average.
- P4. One name per measure (warnings, complexity, duplicated lines); define SonarQube at first use in
      the Introduction (also fixes the garbled "each determined by code checking tool").
- P5. Split overloaded paragraphs: Outcomes, RQ2 opening (table for size groups), weighting, other-AI-tools check.
- P6. Replication paragraph: lead with "five overall numbers match exactly", then the small monthly
      differences and the 89-month bug in plain words; formula to a footnote.
- P7. Abstract vs further analyses: add one sentence that much of the cost may be growth and unusual
      projects, framed as a lead, not a finding (avoids looking self-contradictory).
- P8. Small: "side files", "co-signed commits", why trying many groupings can look clear by chance,
      kappa/"moderate", "month -6" notation, AUC wording.

## Pass 1 applied (2026-12-09)
Done: Approach drafts, why-Claude-Code paragraph, RQ2 window-into-sophistication sentence, A, B, C, D, G,
I (American spelling), J, K, L, M, N, P1 to P8 (P8 partly). 8 pages, no broken references.
Kept the author's own Overleaf wording in the RQ1 Quality line and the RQ2 opening (typos fixed only).
Still open: 8f / checks-table wording, Table I row label "Duplication", abstract length check, one more
fresh-eyes read after the author reviews the new text.

## Limits for the pass
- 7 to 8 pages (it is at 8 now, so additions need matching trims).
- Claims stay within what was measured: skill, effort and scalability were not.
