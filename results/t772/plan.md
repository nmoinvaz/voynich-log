# T772 plan: does a line's opener pair with the restart after a stem on the line above?

Written before any count of the restart pairing. The hypothesis, rule and gate are the ones filed in tasks.csv and #375.

## Question

T658's seven opening pairs tie a line's opener to the opener above. After a plant stem the restart also pairs with the restart above (F811). When line n is split, its restart is the last run start written before line n+1, but it sits mid-line. A glance up takes the cue from what stands above the pen: the restart above should not pair with the opener below (O/E 1.0). A cue from the last run start begun predicts 1.37 or more.

## Units

- Paragraph lines of ZL3b-n (primary) and IT2a-n (beside), read with T762's `written` loader, which keeps unreadable words as `?`. Paragraphs as T770 splits them.
- One unit per pair of consecutive lines n, n+1 of one paragraph whose line n has a drawing gap (`<->`) between two words. Line n may be a paragraph's first line. Line n+1 may be split or not.
- Upper: the first word after line n's first gap. Lower: the first word of line n+1.
- A unit is dropped when the restart, line n's opener or line n+1's opener opens on `?`. No other word is taken in its place.

## Statistic and exchanges

T708's seven-pair total (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh), upper glyph first. Lower openers are exchanged 10,000 times within the page, and again within page x line n's opener class, `Random(772)`. The expectation is exact. The 95% interval of O/E is 2,000 whole-page bootstrap draws, `Random(772)`.

## Control

Line n's opener against line n+1's opener on the same units, under the page exchange: p < .05 and O/E > 1, else **void**. The page x opener class exchange fixes these pairs by construction. This control is not blind: T724 published it on the units where line n+1 is also split (101 against 57.2). The gate run reproduces that figure with T724's code as a check of the pair code.

## Power gate

T739's binomial plant on the restart pairing: 20 page exchanges of the real units, each pushed by T708's plant to a total drawn binomially with mean 1.37 x exact E. Found means p < .05 and O/E > 1 under both exchanges. Fewer than 16 of 20 is **untestable**. Gate run on both readings. The restart's observed total is not computed or written by the gate.

## Verdict (ZL3b decides)

| Verdict | Rule |
|---|---|
| void | control fails |
| untestable | gate finds fewer than 16 of 20 |
| carries (rival) | p < .05 and O/E > 1 under both exchanges |
| glance holds | not carried, gate passed, both interval tops under 1.37 |
| undecided | anything else |

## Fixture

A toy page set with every kind of dropped pair, checked against a hand-written unit list; the two strata; the constants. It also runs T770's and T739's fixtures. Mutants `cross` (pairs across paragraphs), `lastgap`, `before` (word before the gap), `head` (first lines left out), `unread` (next readable word taken), `strata` (class not held) and `cut` (15 of 20) each fail it.
