# T1522: recount of T056

**Verdict: refuted, narrowly. The pair counts do not follow from the stated rule. The call survives.**

The T056 row pairs the last word of a line with the first word of the next line of the same paragraph.
`scripts/t056_edge_lines.py` groups lines by page only, so it also pairs across paragraph breaks.
With that page rule, all 30 logged values reproduce exactly. With the stated rule, 4 of the 15 counts
fail.

## Pair counts

| Text | Logged across | Same paragraph | Same page |
|---|---:|---:|---:|
| Voynich A | 1,443 | 1,323 | 1,443 |
| Voynich B | 2,385 | 1,991 | 2,385 |

First case: `dl/ivtff/ZL3b-n.txt` line 29 (`f1r.6`, ends `<$>`) is paired with line 31 (`f1r.7`, opens
`<%>`). `checks.csv` lists all 120 A and 394 B cases.

The sample size equals the across count, so the two sample counts fail with it. The other 11 counts
match, including within pairs: A 9,675 and B 20,572.

## Draw-based values under the stated rule

Judged run: own stream, one sample and 5 shuffles. All 15 excess and kept values are within
tolerance.

| Text | Within | Across | Kept | Logged within | Logged across | Logged kept |
|---|---:|---:|---:|---:|---:|---:|
| Voynich A | +0.135 | -0.006 | -5% | +0.119 | -0.010 | -9% |
| Voynich B | +0.254 | +0.004 | 2% | +0.250 | +0.016 | 6% |
| Latin | +0.023 | +0.030 | 127% | +0.027 | +0.025 | 94% |
| Vietnamese | +0.139 | +0.124 | 89% | +0.129 | +0.125 | 97% |
| Italian | +0.059 | +0.065 | 110% | +0.070 | +0.069 | 97% |

- The reviewed stream (sample seed 1, shuffle seeds 0 to 4) under the stated rule gives A -6% and B 1%.
- B's across excess depends on the pairing rule. Its 200-seed mean is 0.020 by page and 0.003 by
  paragraph.

## The gates rest on one draw

| Gate | Seeds that pass, of 200 |
|---|---:|
| Voynich A, kept < 50% | 200 |
| Voynich B, kept < 50% | 200 |
| Latin, kept >= 80% | 156 |
| Vietnamese, kept >= 80% | 193 |
| Italian, kept >= 80% | 184 |
| All five together | 139 |

The 200-seed means pass every gate: Latin 101%, Vietnamese 97%, Italian 95% (stated rule).
The share tolerances are wide: 148 points for Latin, 56 for Vietnamese, 63 for Italian. Those three
rows could hardly fail.

## Loader

The logged values need `{...}` letters deleted, the loader in use when T056 was logged. The committed
loader keeps them. By page it gives A -6% and B 7%, with within pairs 9,637 and 20,530. Every value
matches `results/t796/raw/current/t056_edge_lines.md` and F050's caveat.

## Unstated steps

Taken from the reviewed code. Effects are on the replayed stream, stated rule unless noted
(`toggles.csv`, `values.csv`). `unstated.csv` holds the same list.

| Step | Convention | Effect of the other choice |
|---|---|---|
| Transliteration | ZL3b | not tried |
| Pages | `f<n>r/v` only, so fRos is skipped | B within +26, across +7 by paragraph, +10 by page |
| Loci | every `P` type, titles included | not tried |
| Brace letters | deleted (logged loader) | keeping: within A -38, B -42 |
| Alternate readings | first of `[a:b]` | not tried |
| `<->` | splits words | not tried |
| `<~>` and other tags | removed, so the halves join | splitting `<~>`: B within +6 |
| Words | split at `.` and `,`, only a-z kept | not tried |
| Lines with no word | dropped, so their neighbors pair up | blocking: no change |
| Voynich glyph | `cth ckh cph cfh ch sh`, else one letter | letters: A within 0.102, not 0.113 |
| Language text | first 30,000 words of the verses, NFC, lowercase, letter and mark runs | not tried |
| Language glyph | one code point | not tried |
| Language paragraphs | 30 lines of 8 words | fitted to the counts in the blind pass |
| Within sample | `random.Random(1)`, size of the across set | covered by the 200 seeds |
| Shuffle null | 5 shuffles, seeds 0 to 4, second glyphs among the same pairs | covered by the 200 seeds |
| Mutual information | plug-in, bits | not tried |
| Kept share | ratio of the two excesses | not tried |

## How independent

- The blind counts (`blind.csv`, commit fb450d49) came before the reviewed code. By paragraph they
  already missed the across counts. The page variant there was fitted to the report's counts.
- Seen before the blind pass: `coords.py`, `fold.py`, the T405 code and `t117_122.py`, from earlier
  tasks, and my notes on their conventions. The last one uses 5 shuffles and an equal-size within
  sample. T056 imports none of those four files. It imports `vx.py`, `mi` from `t045_separators.py`,
  and through `vx.py` the screen modules.
- The row search also printed the T058, T059, T084, T085, T098 and T1522 rows.
- `t1522_recount.py` reuses `mi` and the priority call from my `t1522_blind.py`. It imports nothing
  reviewed.

## Run

```sh
python3 -I -B scripts/t1522_blind.py ../../voynich-log/dl results/t1522
python3 -I -B scripts/t1522_recount.py ../../voynich-log/dl results/t056.md results/t1522
```

Python 3.10.0, standard library, one process, below-normal priority. The recount takes about 4 min.
Two runs with hash seeds 0 and 4 gave byte-identical `values.csv`, `checks.csv` and `toggles.csv`.
No value depends on set order.
