# T606 plan: the two-scribe pair on traits it was never fitted to

Issue #222. Written and committed before any T606 number was computed. Measurement only; no text is generated.

## Hypothesis (the scribes' process)

T595's two scribes (A at the six-table desk, B with less lifting and more run-on) each write line by line from tables
and cards on the desk. They were built against 12 traits. The later traits (ties to the line above, partner leaves,
split share by size, y and sh line openings, paragraph-start changes) need habits of looking back or starting a
line or paragraph that neither scribe has. Expected: misses there.

## Texts

`results/t595/<A|B>_seed980..984`, loaded with T549's `load`. A book is A plus B of one seed.

## Traits

"25%" means no band was set by the source task: met when the model median over the five seeds is within 25% of the
Voynich value's size and on the same side of the null as the Voynich. "Task band" is met when the median lies inside.

| Trait | Sections | Source and code (imported unchanged) | Band | Null |
|---|---|---|---|---|
| echo peak | A, B | T549 `view`, `echo` | .028 to .088 (T549 `PEAK`, both sections) | 0 |
| same-opening O/E | A, B | T549 `openings` | Voynich +/- .10 | 1 |
| opening MI z | A, B | T549 `openings` | 25% | 0 |
| same word twice O/E | A, B | T549 `openings` | Voynich +/- .15 | 1 |
| partner excess | A+B | T554 `sheet_stats` | -16.59 to -7.72 | 0 |
| partner excess | A, B | T554 `sheet_stats` | 25% | 0 |
| nesting slope | A+B | T554 `sheet_stats` | below +6.47 (T554) | none |
| nesting slope | A, B | T554 `sheet_stats` | 25% | 0 |
| split share at 1,000, 4,000, 8,000 words | A, B | T592 `pagewords`, `curves`, `summary` (random page draws) | 25% | none |
| y-initial words that open a line, share | A, B | T583 `lead` (branch sprite/t583, c19e0b4) | 25% | the text's own share of all words that open a line |
| sh lead-in difference at line start | A+B, A, B | T379 `measure`, on lines from T549 `view` | 25% | 0 |
| paragraph-start vocabulary drop | B | T582 `pairs`, `score` | -.0086 to +.0179 (T582's running-text arm, which placed the Voynich) | 0 |
| paragraph-start vocabulary drop | A* | T582 | 25% | 0 |
| paragraph-start glyph-mix jump | B | T575 via `t492_swaps.score` | +.0043 to +.0175 (T575's topic arm, which placed the Voynich) | 0 |
| paragraph-start glyph-mix jump | A* | same code (value reported by T556) | 25% | 0 |

\* Descriptive in the source task (few pairs or not scored by its rule). Listed, marked, and not counted as a miss
of the model in the headline count.

T592 counts 2,000 words too; the issue asks for 1,000, 4,000 and 8,000 only.

## Control, run first

Each Voynich value, computed through the same code path, equals the value its task reported, at the reported
precision. A value that does not match is reported and its row is left out of the verdicts.

## Scoring

- Model value: median over seeds, with the lowest and highest seed.
- Distance: how far the median lies outside the band, divided by the band's width (0 when met). For the one-sided
  slope band the width is 6.47 minus the Voynich value. A median inside a 25% band but on the wrong side of the
  null is a miss with distance 0, flagged.
- Misses are ranked by distance.

## Abstaining

A trait whose code cannot run on the generated text is marked untestable; the method is not rewritten. A trait that
yields no value on 3 or more of 5 seeds (for example under T379's minimum of 30 words) is untestable.
Seeds are not replaced. Anything chosen after seeing results is labeled exploratory.

## Can the evidence go both ways?

Yes: each trait can be met or missed by the saved texts. Several 25% bands are narrow against seed noise (values
near their null); those misses say less than the banded ones.
