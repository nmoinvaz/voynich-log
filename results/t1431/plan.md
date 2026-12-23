# T1431 plan: independent recount of T106's Voynich line traits

Written before any count. Python standard library only. T106's scripts (`t106_verse.py`, `t101_104.py`,
`t056_edge_lines.py`, `t095_100_battery.py` and their imports) are not imported, run or read until
`counts.csv` from my own code exists; they are read afterwards only to settle unstated steps.

## Hypothesis

T106's Voynich values follow from T106's stated rule when recomputed by a runner who did not write it:

| Value | A | B | Source |
|---|---:|---:|---|
| Lines | 1,557 | 2,467 | results/t106.md |
| Words per line | 7.2 | 9.3 | results/t106.md |
| First-symbol info (not one of the two measures; reported only) | 2.5% | 3.9% | results/t106.md |
| Last-symbol info | 2.1% | 2.6% | results/t106.md, F102 |
| Coupling kept across lines | -9% | 6% | results/t106.md, F102 |
| Across-line pairs | 1,443 | 2,385 | results/t106.md |

Dante, the Latin hymns and the 8-word cuts are out of scope and taken as printed.

## Definitions taken from the reports T106 builds on (T106 row, T104, T098, T056, T045)

* Last-symbol info (T104 table and row): share of last-symbol entropy explained by place in the line,
  place being first, middle or last word of the line. Info = MI(place; last glyph of the word) / H(last glyph),
  over all word tokens in the A (or B) lines. First-symbol info is the same with the first glyph.
* Edge MI excess (T045): MI(last glyph of a word; first glyph of the next word) minus its value after
  shuffling. T056's note says the first baseline (mixed marginals) was replaced by an own-start shuffle,
  so the shuffle permutes next-word first glyphs among the pairs of the same sample.
* Coupling kept across lines (T098, T056): excess across (last word of a line, first word of the next
  line, same paragraph) divided by excess within lines (adjacent words inside a line), within sample drawn
  to the size of the across set.
* Currier language A or B from the page `$L` tag of ZL3b.

## Unstated steps and my pre-count choices (tested against the reviewed code afterwards)

| # | Step | My choice before counting |
|---|---|---|
| 1 | Which loci are lines | text lines of type P (`@P`, `+P`, `*P`, `=P`); labels, circles, radials and non-P excluded |
| 2 | Paragraph | a line starting `*P` or `@P` opens one; `+P`/`=P` continue |
| 3 | Word splits | `.` and `,` both split; `<-` / `<~` gap marks ignored |
| 4 | Markup | `[a:b]` takes `a`; `<...>` removed; `@NNN;` rare codes read as one symbol; `?` kept as a symbol |
| 5 | Braces | logged-era loader: letters inside `{...}` deleted. Current loader: letters kept. Both reported; the logged-era reading decides |
| 6 | Glyph units | cth ckh cph cfh ch sh as one unit each, else one character; apostrophe attached to the unit before it |
| 7 | Line filter | the smallest word-count filter that gives the printed line counts 1,557 and 2,467 (candidates: >=1, >=2, >=3 words); T104's smaller counts (1,514, 2,439) are checked the same way |
| 8 | Draws | within samples without replacement; seed 1431; 1,000 draws; one own-start shuffle per set per draw |

## Tolerances (fixed now)

| Kind | Rule |
|---|---|
| Counts (lines, across pairs, words per line) | equal to the last printed digit |
| Info shares | equal to the printed digit (rounded to 0.1 point); computed in exact arithmetic, no draws |
| Coupling kept (draw based) | |own - target| <= 4 * sqrt(SE_target^2 + SE_own^2) + 0.005 (half the last printed digit, integer percent). SE_own = per-draw SD / sqrt(1,000). SE_target = own SE * sqrt(own draws / target draws) with target draws read from the reviewed code afterwards; if the code ran one draw, SE_target = the per-draw SD |
| Pooled case | not expected: no p or share sits at 0 or 1 |

## Deciding rows

Lines, across pairs, last-symbol info and coupling kept, for A and B, under the logged-era loader.
Words per line and first-symbol info are checks, not deciding rows. The current loader's values are reported
beside them and do not decide.

## Decision

* supported: every deciding value matches under the logged-era loader, and the call follows. The call
  uses T106's own rule on the Voynich side: last-symbol info >= 2.1% and retention <= 50% in both A and B.
  A's last-symbol info sits at the bar's edge (2.1%), so the call also needs the unrounded A value
  >= 0.0205 to print as 2.1%.
* refuted: one deciding value fails under that reading, with the case named at file:line.
* undecided: a check cannot run.

Mechanism framing: each line is a physical row a 15th-century scribe wrote between ruled or imagined
margins; the recount tests only the counts.

## Resources

One process, `nice -n 10`, under 20 minutes. Nothing committed or posted.
