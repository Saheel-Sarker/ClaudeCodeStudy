# Draft for Results, RQ2 (item 9 on the edit list)

Drafted 2026-12-09, waiting for the author's yes. Put into report.tex at the final pass.
Changes asked for: say "CLAUDE.md size" (drop the project-size explanation), make "share rated Yes"
clear, make "not supported" and "not clear" clear.

## Paragraph 1

Longer `CLAUDE.md` files do not come with smaller quality costs (Figure 2, top row). I split adopters
into three equal groups by file length, at 78 and 143 lines, holding 121, 115 and 118 adopters. If
longer files helped, the large group would have the smaller costs. It has the larger ones, so the
answer is *not supported*. The gap is also *not clear*: with this many projects it could be chance, so
it does not show that longer files make things worse either. In the small group warnings rise by 16.0%,
in the medium group by 28.5% and in the large group by 34.2%. Complexity rises by 32.3%, 64.9% and
61.7% in the same three groups. None of the steps between neighbouring groups is clear, on either
outcome or on the combined score (warnings and complexity together).

## Paragraph 2

Longer files more often tell the agent how to work. A language model rated each file on whether it
gives quality instructions, such as running tests or following project conventions, and the share
rated Yes rises from 52% in the small group to 71% and 86%. The groups also differ in when they
adopted. The large group is mostly window 2 adopters (61 of 118) and the small group mostly window 3
(65 of 121), and window 2 has the largest costs of the three windows (Section RQ3). So some of the
large group's extra cost may come from timing, not file length; this is a description, not a test.

(Dropped: the 0.08 correlation between file size and project size. Could go in the appendix.)

## Paragraph 3

The checks mostly agree. Splitting adopters into just two halves, shorter and longer files, gives the
same answer, and so does keeping only projects in languages SonarQube can fully analyse. One check
points the other way. Instead of file length, it compares files that give quality instructions (rated
Yes by the language model) with the rest. Files rated Yes have lower warnings and lower complexity, and
their combined score rises by 51% against 183% for the others. This is *supported*, but still *not
clear*, because my rule asks for both outcomes to be clear. The combined score alone is clear; I note
that after seeing the results, as the rule did not ask for it. Neither the main test nor this check is
clear, so neither is a finding, but together they hint that what a file says may matter more than how
long it is.
