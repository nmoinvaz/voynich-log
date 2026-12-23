# T1424: independent recount of T063

**Verdict: supported.** All seven deciding rows match under the reviewed code's conventions and the
loader as it ran when T063 was logged (letters inside `{...}` deleted). The call stays undecided.

The printed rho and p hold only for T063's one set of shuffle seeds. The call holds for all 200
other sets tried.

## Deciding rows

| Row | T063 | Recount | Tolerance | Match |
|---|---:|---:|---:|---|
| A pages | 11 | 11 | exact | yes |
| B pages | 52 | 52 | exact | yes |
| A rho | -0.48 | -0.4818 | .005 | yes |
| B rho | -0.26 | -0.2632 | .005 | yes |
| A p | .135 | .1349 | .0437 | yes |
| B p | .060 | .0605 | .0305 | yes |
| call | undecided | undecided | exact | yes |

No deciding row fails, so checks.csv names no failing deciding case. Its failing rows are all
one-step variants, marked deciding "no", each with the target's file:line.

## Committed loader

T155 (2026-12-18) changed `scripts/vx.py:37` to keep brace letters. The committed code no longer
reproduces results/t063.md:3-4.

| Value | T063 | Committed loader |
|---|---:|---:|
| A pages | 11 | 10 |
| A rho | -0.48 | -0.13 |
| A p | .135 | .726 |
| B pages | 52 | 52 |
| B rho | -0.26 | -0.20 |
| B p | .060 | .157 |

A loses f8r, which has 150 words with brace letters deleted and 149 with them kept. The call stays
undecided.

F056 predates T155. T792 sent on for rerun only findings with more than 2% of units respelled, and
T063 had 1.04% (results/t792/finding_counts.csv:31), so it was not rerun.

## Other shuffle seeds

200 replicates, each with its own 5 shuffles per page and 2,000 permutations.

| Value | T063 | Mean | SD | Lowest | Highest | Prints as T063 |
|---|---:|---:|---:|---:|---:|---:|
| A rho | -0.48 | -0.49 | 0.154 | -0.88 | -0.04 | 3 of 200 |
| B rho | -0.26 | -0.25 | 0.050 | -0.38 | -0.10 | 14 of 200 |
| A p | .135 | .170 | .157 | .002 | .920 | 1 of 200 |
| B p | .060 | .093 | .080 | .006 | .484 | 0 of 200 |

All 200 give "undecided". The logged values sit near the middle of each spread.

## Unstated steps

The report and task row leave these open. Each takes the reviewed code's convention.

| Step | Convention | Where | If done otherwise: A rho, B rho |
|---|---|---|---|
| Braces | letters deleted, as when logged | vx.py:37 before T155 | kept: -.13, -.20; A has 10 pages |
| Drawing gap `<->` | splits words | vx.py:36 | joins: -.27, -.21; A has 9 pages |
| Comma | splits words | vx.py:37 | not tried |
| `[a:b]` | first reading | vx.py:36 | not tried |
| Other `<...>` | removed | vx.py:37 | not tried |
| Words kept | a to z only | vx.py:38 | not tried |
| Loci | paragraph (P) only | vx.py:33 | not tried |
| Pages | `fNr` or `fNv` headers with `$L` A or B | vx.py:30, vx.py:33 | not tried |
| 150 words | counted after cleaning | t063_two_processes.py:30 | not tried |
| Relative: unit | EVA letters | t054_selfcite.py:8-14 | not tried (T1412 tried it for T054) |
| Relative: lookback | 10 words, same page, over all words | t054_selfcite.py:16-22 | not tried |
| Edge MI: unit | ch, sh and benched gallows as one glyph | song_check.py:22 | EVA letters: -.60, -.32 |
| Edge MI: pairs | consecutive words of the page, across lines | t063_two_processes.py:34 | within lines: -.51, -.27 |
| Shuffles | 5 per page, `Random(s).sample`, s = 0 to 4, shared by both measures | t063_two_processes.py:32-35 | other seeds: table above |
| Rank ties | ordinal, in page order | t063_two_processes.py:10-13 | average ranks: no change |
| p | two-sided, `Random(0)`, (hits + 1) / 2001 | t063_two_processes.py:20-24 | not tried |

The two measures use different units: EVA letters for the relative, glyphs for edge MI. Neither the
report nor the task row says so.

The variants were run after the blind pass and are exploratory. None changes the call.

## Exactness

- Permutation comparisons use integer rank sums.
- The relative excess is ranked in floating point, as the reviewed code does. Exact fractions rank
  the pages identically, and no two pages tie.

## What ran

Python 3.10.0 standard library on surface-laptop-4, one process, below-normal priority. D is
~/Source/voynich-log/dl/ivtff/ZL3b-n.txt, byte-identical to the copy the reviewed loader reads.

| Step | Command | Exit |
|---|---|---:|
| Blind pass, output blind.txt (commit e99de27c) | `py -3.10 -I -B scripts/t1424_blind.py D` | 0 |
| Judged run (commit e3029802) | `py -3.10 -I -B scripts/t1424_recount.py D results/t1424` | 0 |
| Second run into <scratch> | `py -3.10 -I -B scripts/t1424_recount.py D <scratch>` | 0 |
| Compare checks, pages, replicates, recount.txt | `cmp` | 0 |
| Reviewed script, committed loader | `scripts/t063_two_processes.py`, output crosscheck.txt | 0 |
| Reviewed script, brace line rewritten in memory | same output as results/t063.md | 0 |

The reviewed script was run only after the counts were committed.

## Blind pass

It gave 9 A pages, rho -.13, p .744, and 52 B pages, rho -.22, p .121. It joined words across
`<->` and used EVA letters for edge MI. It also dropped every word with a character outside a to z,
which plan.md states only for `?` and apostrophes.

The pass was not fully naive. results/t1412/README.md, read beforehand, discloses how the shared
loader treats braces, commas and alternative readings.

## Disagreements with the text

- results/t063.md:3-4 reproduce only with the pre-T155 loader.
- findings.csv:57 quotes rho and p to two places. Other seeds move A's rho with an SD of .15.
- results/t063.md gives no page rule, shuffle count, draw count or seed.
