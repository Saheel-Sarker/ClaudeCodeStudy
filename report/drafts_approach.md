# Approved drafts for the Approach section (items 6 and 7)

Approved 2026-12-08. Put into report.tex at the final pass, then check the page count.
Italics shown as *word* become \emph{word}.

## Outcomes (B. Data)

I scan each project once a month, from six months before adoption to four months after, with
SonarQube Community 25.4, the version the original used.

**Speed:** *commits* and *lines added* measure how much work lands.

**Quality** (higher is worse):
- *Warnings:* issues SonarQube's default rules report, such as unused variables or overly long functions.
- *Cognitive complexity:* how hard the code is to follow. Each branch or loop adds a point, and nesting adds more.
- *Duplicated lines:* the share of lines repeated elsewhere in the project.

**Limits:** The original scanned 20 months. My window is shorter because scanning takes time, so the
overall effect reflects the first months. SonarQube does not analyse Rust, C, C++ and some other
languages, and skips C# (which needs a build step), so for about a third of projects the results come
mostly from side files. The original probably had the same gap. I keep all projects and check again
with only the analysed languages. A project with a month that cannot be scanned is left out.

## RQ1: does the Cursor pattern show up again?

- The *speed gain* holds if lines added rise in months 0 and 1, then are no longer clearly up in months 2 and 3.
- *Warnings* and *complexity* hold if they rise clearly overall and stay above zero in months 2 and 3.

Anything in between is "mixed", and no effect is "not shown". For each outcome, Claude Code and Cursor
either "differ" or "cannot be told apart". The two studies average different follow-up lengths, so I
also plot months 0 to 3 for both (Cursor re-estimated from the authors' data), and I report a check on
the months before adoption.

## RQ2: do larger instruction files go with smaller costs?

Size is the number of lines in CLAUDE.md, plus files it imports with @ (one level), at adoption. Files
that only point to another file are counted separately. I compare the largest third with the smallest
on warnings, complexity and a *combined score*, log(warnings+1) + log(complexity+1), which counts a
rise in either about equally. Each result is "supported", "leans supported", "leans against" or "not
supported", and clear or not clear. If warnings and complexity disagree, it is "mixed", and the
combined score says which way it leans.

I check this by splitting at the median, and by content instead of size: Claude Opus 5.5 rated whether
each file gives quality instructions, before any outcome was estimated. My own ratings of 50 files,
made without seeing the model's, agreed moderately (Appendix A).

## RQ3: do later adopters pay a smaller cost?

I split adoption dates at two model releases, fixed in advance:
- *Window 1:* March 2025 to Sonnet 4.5 (29 September 2025)
- *Window 2:* then to Opus 4.6 (5 February 2026)
- *Window 3:* then to June 2026

I compare window 3 with window 1 using the same labels and combined score, and check whether lines
added are still clearly up in months 2 and 3 of each window. A window with fewer than 50 adopters is
merged with its neighbour. As a check, I also look for a trend across windows.
