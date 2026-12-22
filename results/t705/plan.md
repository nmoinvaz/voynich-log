# T705 plan: do the opening pairs cross a paragraph break?

Written and committed before any observed count. The gate phase computes breaks, strata, the
exact expectation (from the opener inventories alone), 10,000 exchanged totals and the plants. It
does not count the seven pairs in any real break. `score` runs after the gate is pushed.

## Rule as run

- Readings: ZL3b-n (primary), IT2a-n beside. Paragraphs, pages, Currier languages and sections
  come from the T644 and T658 loader chain (`study.roles.original.T.build`, section `$I`). Classes
  are T658's 12 opening classes.
- Unit: a break. For each pair of consecutive paragraphs on the same page and in the same
  language, the class of the last line's first glyph (above) and the class of the next paragraph's
  first-line first glyph (below). A one-line paragraph is both first and last.
- Statistic: the total count of the seven pairs (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh), upper
  opener first.
- Null: exchange the below openers among breaks of the same Currier language and section (stratum
  = language, section). The above openers stay. 10,000 exchanges, `Random(705)`. The exact
  expectation of each pair is the sum over strata of n(above = x) n(below = y) / n. The simulated
  mean must match the exact total within four standard errors. p is the upper tail,
  (1 + #null >= observed) / 10,001.
- Gate, on exchanged data only: for each reading, 20 fresh exchanges of the real breaks are
  planted. A plant swaps below openers between two breaks of one stratum until the seven-pair total
  equals round(1.3701 x the exact expectation), taking only swaps that do not overshoot. 1.3701 is
  T658's pooled ZL ratio (647 observed over 472.21 expected; the script recomputes it and requires
  1.37). The reading is testable when at least 16 of 20 plants give p < .05 against the exchange
  null. 20 unplanted exchanges give the false positives.
- Call, per reading: untestable if the gate fails. Crosses if the gate passes, p < .05 and O/E is
  above 1. Stops if the gate passes and p > .2. Otherwise undecided. ZL3b decides. IT2a is beside.

## Beside (descriptive, no gate of their own)

- Each pair's O and E across breaks.
- Breaks in language A and in language B apart (each with its own exchange null, `Random(705)`).
- The same statistic inside the paragraph: first-line opener above second-line opener, for paragraphs
  with at least two lines on the pages that have a break. Same strata, same exchange (second-line
  openers exchanged within language and section). It shows the size of the tie where T658 found it.

## Checks

- Fixture: break building (same page, same language, one-line paragraphs, cross-page pairs
  excluded), the inside set, the pair count, the exact expectation against enumeration of every
  order of the below openers in a toy set of strata, and plant bookkeeping (above openers kept,
  stratum inventories kept, target reached). `--mutate=page` (breaks may cross a page turn) and
  `--mutate=plant` (target off by one) both fail it.
- T658's `fixture` for the classes.
- Score refuses to run unless the gate file exists and its break count matches.

## Run

`scripts/t705_run.sh gate`, then `score`, then `report`.
