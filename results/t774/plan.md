# T774 plan: does the opener tie jump a gallows head to the paragraph before?

Written before any count of this pairing or of its units. The hypothesis, rule and gate are the ones filed in tasks.csv and #377.

## Question

T658's seven opening pairs tie a line's opener to the opener above. At line 2 of a new paragraph the start straight above is the head's gallows, which leads none of the seven pairs. A glance at the start above therefore predicts no tie with anything earlier (O/E 1.0). A memory of the last continuing-line opener written, the previous paragraph's last line, predicts the tie (about 1.37).

## Units

- Paragraph lines of ZL3b-n (primary) and IT2a-n (beside). Words come from T762's `written` loader, which keeps unreadable words as `?`. Paragraph flags come from T760's lines, split as T767 does (`<%>`, `<$>`, page change).
- One unit per pair of consecutive paragraphs on one page. The new one's first line carries `<%>` and T760's `classify` calls its first word gallows (p, t, k, f or G). Both have at least two lines.
- Upper: T658's class of the first glyph of the previous paragraph's last line. Lower: the same for line 2 of the new paragraph.
- A unit is dropped when either of those two glyphs is `?`. No other word is taken in its place.

## Statistic and exchange

T708's seven-pair total (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh), upper glyph first. Line 2 openers are exchanged 10,000 times among the units of one page, `Random(774)`. E is the exact expectation. p is the upper tail, (1 + draws at or above O) / 10,001. A page with one unit cannot move; it adds the same to O and to every draw. The 95% interval of O/E is 2,000 whole-page bootstrap draws, `Random(774)`.

## Control

Adjacent continuing lines (neither a paragraph's first) on the pages that have a unit, under the same exchange of the lower openers within page. It must give p < .05 and O/E > 1, else **void**. This tie is known from T658, so the control checks the code and the page set.

## Power gate

T739's binomial plant: 20 page exchanges of the real units, each pushed by T708's plant to a total drawn binomially with mean 1.37 x exact E. Found means the plant completes and p < .05. Fewer than 16 of 20 is **untestable**. Gate run on both readings. The units' observed total is not computed or written by the gate.

## Verdict (ZL3b decides)

| Verdict | Rule |
|---|---|
| void | control fails |
| untestable | gate finds fewer than 16 of 20; O/E is reported as description |
| carries (memory) | O/E > 1 and p < .05 |
| glance holds | not carried, gate passed, interval top under 1.37 |
| undecided | anything else |

## Limits fixed in advance

- A hit cannot tell memory from looking two lines up, past the head.
- A miss cannot tell a glance from a memory that is reset at each new paragraph.

## Beside, with no verdict

Currier A and B; IT2a; O/E per pair.

## Fixture

A toy page set with one break of every dropped kind, checked against a hand-written unit list and control list; the page strata; the verdict table; the constants. It also runs T767's and T739's fixtures. Mutants `cross` (breaks across a page turn), `head` (any head word), `mark` (no `<%>` needed), `short` (one-line previous paragraph kept), `first` (upper from the previous paragraph's first line), `control` (head lines kept in the control), `strata` (exchange by language) and `cut` (15 of 20) each fail it.

## Run

`scripts/t774_run.sh fixture`, `gate`, then `score` and `report` after the gate is pushed.
