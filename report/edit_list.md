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

## Raised by Claude, not decided yet
- A. Related Work: "analyzed 253 ... files and find" should be "found".
- B. Research Questions: "an Agent" to "an agent"; "Claude Model(s)" to "Claude models".
- C. RQ2 no longer says that "sophisticated" is measured by instruction file size.
- D. "JIT group project" may be unclear to a reader outside the course.
- E. Changes table: the look at adopters whose results diverge says "Not done", but the further
     analyses partly did it.
- F. Future Work: the stretch-goal sentence could move to the changes table.

## Limits for the pass
- 7 to 8 pages (it is at 8 now, so additions need matching trims).
- Claims stay within what was measured: skill, effort and scalability were not.
