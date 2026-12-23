# T1335 plan: recount of T724's restart pairs after a plant stem (#938)

Written before any count. Read so far: issue #938, `results/t724/t724.md`, `plan.md`, `notes.md`, T724's
`tasks.csv` row and finding F814. `results/t724/` was listed, no other file in it was opened, and no
`scripts/t724*` was opened.

I hold no memory of T724's code. My auto-memory index was loaded at session start. It carries one-line
parser hints from other tasks, not about T724. I did not open its handover file.

Runner: Mac mini, python3.14 `-I -B`, standard library, one process at nice 10, as the coordinator
assigned (the issue names surface-laptop-4 and Python 3.10). Data: `~/Source/voynich-log/dl/ivtff`.
Solver commit 73d38a1c, built at task start by standing rule; no script here calls it.

## What is counted, in ZL3b-n and IT2a-n

Units, the three partners, the opener reference, seven-pair O and exact E, O/E, upper-tail p, the
page-bootstrap interval, the same-glyph O, E and O/E, the per-pair and per-class tables, and the verdict.

## Parse steps

Steps marked * are not stated in the allowed files. They are my choice until the code is read.

1. Loci are lines `<page.number,Xtype> text`. Keep types that start with P, titles (Pt) included.*
2. A paragraph starts at `<%>` and ends after `<$>`. Lines n and n+1 are consecutive P loci of one page
   and one paragraph; other loci between them are skipped.*
3. Remove `<!...>` comments. `[a:b]` becomes a. Drop ligature braces. `@NNN;` becomes one unknown
   glyph.*
4. `<->` is the plant-stem gap. Each reading uses its own marks.* `.`, `,` and `<~>` separate words.*
5. Words holding `?` or unknown glyphs are kept.*
6. A line is split if it has words both before and after its first `<->`.*
7. First-glyph class: `ch` is C, `sh` is H, else the first glyph among q o d y s t k p f, else X.*
8. Unit: lines n and n+1 both split. Lower word: first word after the first `<->` of line n+1. Upper
   word: (i) first word after the first `<->` of line n, (ii) first word of line n, (iii) first word of
   line n+1. Openers row: upper is the first word of line n, lower the first word of line n+1.
9. Seven pairs, upper then lower: y>o, y>d, o>q, d>q, s>q, q>ch, q>sh.
10. E is exact: per page, sum of (upper count a) x (lower count b) / units on the page. O/E is O / E.
11. p: 10,000 exchanges of lower classes within pages, `random.Random(724)` afresh per row,
    (1 + draws at or above O) / 10,001. The simulated mean must be within 4 SE of E.
12. Interval: 2,000 whole-page bootstrap draws, `random.Random(724)` (T724 used numpy, not allowed
    here), 2.5 and 97.5 percentiles with linear interpolation.
13. Same glyph: per class c, O is units with upper and lower both c; E as in step 10. The total is over
    the 12 classes.

## Tolerances

| Value | Match |
|---|---|
| Units, pages, O (seven-pair, per pair, same-glyph, per class) | exact |
| E (exact, no draws) | equal at the printed decimals |
| O/E (O over exact E, no draws) | equal at the printed decimals |
| p | within 4 x sqrt(2) x sqrt(p(1-p)/10,000) + half the last printed digit; p is mine |
| Interval bound | within 4 x sqrt(2) x SE + 0.005; SE is the sd of my bound over 20 more bootstraps of 2,000 draws (seeds 1001 to 1020) |

Target and own draw counts are equal, so SE_target = SE_own.

## Deciding rows

Every quantity named in the hypothesis or F814, in ZL3b, and the same quantity in IT2a as T724's report
gives it ("IT2a the same"):

- units and pages;
- O, E, O/E of (i), (ii), (iii);
- p of (i) and (iii);
- same-glyph O/E of (i), (ii), (iii);
- the opener reference's O/E and interval;
- the glance call.

Not deciding, compared and reported: E and O/E per pair, per-class same-glyph counts, partner intervals,
p of (ii) and of the openers, same-glyph O and E, opener O and E. The gate is out of scope and is not
run or compared.

## Decision

The call applies T724's table in order, taking the three partners as testable: glance if (i) has O > E
at p < .05 and neither (ii) nor (iii) does; else recall if (ii) does and its O/E is at least (i)'s;
else own-line if (iii) does; else mixed. IT2a is called the same way.

supported: every deciding value matches and the call is glance. refuted: a deciding value fails, judged
under the reviewed code's convention for unstated steps, with a concrete case. undecided: a check cannot
run.
