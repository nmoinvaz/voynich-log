# T1108 plan: independent recount of T772's plant-stem restart test

Written before any count. Inputs read for this plan: results/t772 README.md and plan.md, finding F864.
Before this plan was written, the first ~40 lines of results/t772/notes.md and t772.md were also
opened by mistake. They gave intermediate unit counts (e.g. 3314 continuing pairs, 106 first-line
units, 451 split-below) and the control row. These are not used to set any convention. Listed here
so the reader can discount the independence.

Commit is not possible for this agent. plan.md's sha256 and mtime are recorded in
results/t1108/counts_log.txt by the script at run time, ahead of any total.

## Hypothesis

T772's counts follow from its stated rule when recomputed without its code: over 569 ZL3b line pairs
the seven-pair total between the restart above and the opener below is 92 against 82.5 expected
(O/E 1.12 page exchange; 1.06 with line n's opener class held), 95% interval tops 1.26 and 1.15, and the
opener above carries 118 against 66.6 (O/E 1.77) on the same lines.

## Rule as stated (T772 plan)

- ZL3b-n, Currier A and B pages. Paragraph lines. One unit per pair of consecutive lines n, n+1 of
  one paragraph whose line n has a drawing gap `<->` between two words. Line n may be the first line;
  line n+1 may be split or not.
- Upper = first word after line n's first gap (restart). Control upper = line n's first word.
  Lower = line n+1's first word.
- Drop a unit when the restart, line n's opener or line n+1's opener opens on `?`.
- Statistic: seven pairs y>o, y>d, o>q, d>q, s>q, q>ch, q>sh (upper glyph first) = total O.
- Expectation exact: lower glyphs exchanged within page; and within page x line n's opener class.
- Interval: 2,000 whole-page bootstrap draws of O/E. p: 10,000 exchanges.

## Conventions I fix now where the plan is silent (primary; chosen a priori, listed in README)

| # | Step | Primary convention |
|---|---|---|
| U1 | Glyph = first glyph of word; units `cth ckh cph cfh ch sh`, else one character | as stated in task notes |
| U2 | Apostrophe `'` | dropped before reading glyphs |
| U3 | `[a:b]` alternatives | first alternative a (nested allowed) |
| U4 | `{..}` ligature | braces dropped, content kept |
| U5 | `@NNN;` rare-glyph code | one opaque glyph `X`; never in the seven pairs |
| U6 | `<!...>`, `<%>`, `<$>` | removed; `<%>` starts and `<$>` ends a paragraph |
| U7 | comma | word break |
| U8 | `<->` | drawing gap and word break; the restart is the text after it up to the next break; needs text on both sides in the line |
| U9 | `<~>` | removed, text joins; not a gap |
| U10 | Paragraph | consecutive P-type loci (second locus char `P`) between `<%>` and `<$>`; non-P loci between them are skipped |
| U11 | Pages | folio header with `$L=A` or `$L=B`; exchange within folio |
| U12 | Bootstrap | pages that hold at least one unit, resampled with replacement, O/E = sum O / sum E |
| U13 | p | one-sided, (k+1)/(N+1) |
| U14 | `?` | word starts with `?` after U3 to U9 cleaning |

After the primary counts are written to checks.csv, I read the reviewed scripts. Where they use another
convention, I rerun under it and judge the numbers under that, per the task notes. Each such step
is a plan defect in the unstated-steps table, not a failing check. Variants run before reading the
code are labeled exploratory: comma joins (U7), `<~>` splits (U9), all-P-locus paragraphs by `*`/`=`
codes (U10), second alternative (U3).

## What favors T772 over the strongest alternative

Strongest alternative: T772's count depends on a parse choice (U7, U8, U10) so that a different but
equally reasonable reading moves 92 or 569. Favored if the recount under the primary rule gives 569 and
92 exactly. Refuted if a stated number fails, with the case named (file:line of the unit).

## Decision rule (fixed)

| Verdict | Rule |
|---|---|
| supported | 569 units and O = 92 exact; E 82.5 and 86.6 to one decimal; O/E 1.12 and 1.06 to two; interval tops 1.26 and 1.15 within 3 Monte Carlo SE of mine (SE from 10 reseeded runs) and equal at two decimals |
| refuted | any of those fails; concrete case named |
| undecided | a check cannot run |

Also checked, not decisive: the control (118, 66.6, 1.77), IT2a, the p values (.062, .053) within 3 SE.
Draw-based values use my own seed (1108). Expectations are exact; the only Monte Carlo values are
intervals and p values.
