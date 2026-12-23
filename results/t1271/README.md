# T1271 · Recount of T765 (line-opener length against the opener above)

**Supported: T765 follows from its rule.** All 75 deciding values match, and so do the 129 beside
ones. One deciding match needs a departure from my plan: the ZL3b B "Expected" 445.7 is a mean of
draws, which the plan had wrongly listed as exact.

| Reading | Section | Pairs | Excess (T765 / mine) | p (T765 / mine) | Gate detected (T765 / mine, of 20) |
|---|---|---:|---:|---:|---:|
| ZL3b | A | 1323 | -.020 / -.0200 | .8733 / .8734 | 20 / 18.0 |
| ZL3b | B | 1988 | +.011 / +.0111 | .2583 / .2605 | 19 / 17.7 |
| IT2a | A | 1304 | +.003 / +.0034 | .4232 / .4224 | 19 / 18.2 |
| IT2a | B | 1973 | +.034 / +.0339 | .0233 / .0255 | 19 / 18.2 |

ZL3b B second-glyph class, p from the exact distribution:

| Quantity | T765 | Mine |
|---|---:|---:|
| Pairs | 1863 | 1863 |
| Same class | 472 | 472 |
| Expected | 445.7 | 445.774 |
| O/E | 1.059 | 1.0588 |
| p | .0103 | .0101 |

The calls follow: ZL3b "first glyph only", IT2a "mixed", gate passed.

## The one departure

The plan froze "expected" as exact, equal at the printed decimal. The exact value 445.774 prints
445.8, so under that wording this row fails. The reviewed code takes it as the mean of 10,000
draws (scripts/t765_len.py:215), so it falls under the issue's draw rule: the gap of .074 is
inside 3 SE plus half a digit (.38). O/E and p, the numbers the hypothesis names, match either way.
Three beside rows pass the same way: IT2a A expected and O/E, and IT2a B expected.

## How independent

- The plan was pushed before any count.
- The first pass (45aae2f4, `blind.json`, `blind_checks.csv`) was pushed before I opened any T765,
  T328, T343, T658 or T762 script. No T765 log or JSON was opened at any point.
- Its loader guesses drew partly on my note from an earlier recount that used T328's loader
  (a-z words, `[a:b]` first, `<->`).
- The first pass failed 26 of 75 deciding rows. Both calls already agreed.
- The conventions below were then taken from the code. So the match of pair counts, movable counts
  and observed correlations is fitted to them, not found independently.
- The draws are from my own seeds. p values, interval bounds and gate rates are independent draws.

## Unstated steps

| Step | Reviewed convention | First-pass guess | Effect |
|---|---|---|---|
| Braced letters `{..}` | letters kept | word dropped | ZL A excess -.0193 to -.0200, movable 882 to 884 |
| `<~>` inside a line | neighbors joined | split | none |
| `@` locus marker | starts a paragraph | `<%>` only | B pairs 1990 to 1988 (ZL), 1975 to 1973 (IT2a) |
| Line with no kept word | dropped, its neighbors pair | kept, unpaired | ZL B pairs 1987 to 1988 |
| Movable pair | two or more lengths above and below | below only | 952, 1696, 918, 1685 to 884, 1661, 848, 1650 |
| Word separators | `.` and `,` | whitespace too | none seen |
| Second glyph expected, MI expected | mean of 10,000 draws | exact | see the departure above |
| Mutual information | natural log | bits | four beside values; p unchanged |
| Words as written | apostrophes removed, rare code one unit, braces kept | words kept as spelled | beside table only |
| Plant | random movable pair and partner, swap if rho rises | same | none |
| Excess needed, highest possible | 95th percentile and maximum, less the exact mean | same | none |
| Bootstrap | a page drawn twice is two pages, linear percentiles | same | none |
| Pages, glyphs, classes | `f<n>r/v` with `$L`, six multi-letter glyphs, 12 classes | same | none |

File and line for each are in `unstated.csv`. `toggles.txt` has each loader and movable convention
flipped alone.

## Limits

- The gate tolerance for a count out of 20 is wide (about 4.5). My per-copy detection rates are .88
  to .91 from 2,000 copies, which puts each gate above 16 of 20 on average.
- Beside rows come from 10,000 draws and 8 bootstrap batches.

## What ran

| Step | Exit |
|---|---:|
| `t1271_recount.py --fixture` | 0 |
| `t1271_recount.py DL OUT` | 0 |
| `t1271_recount.py --toggles DL` | 0 |
| `t1271_compare.py results/t765/t765.md OUT/recount.json OUT/checks.csv` | 0 |

Run twice: `recount.json`, `toggles.txt` and `checks.csv` are byte-identical. Python 3.10, standard
library, one process at below-normal priority. An earlier start of the two runs exited 1 on an
integer overflow in a spread I had added without testing; it wrote no output.

The comparison has a negative control: it asserts that every excess shifted by .05 fails. The
recount asserts each correlation against a second formula.

No checks.csv row fails.
