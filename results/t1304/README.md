# T1304 · Recount of T680

**supported.** All 13 deciding rows match, and T680's label stays undecided (F765). The exact
counts match only under parse conventions taken from the reviewed code. One draw-based row, D5,
passes under the judged seed but under only 9 of 20 other seeds.

## Deciding rows

GC2a continuing lines unless named. D rows use 10,000 exchanges from `Random(1304)`.

| Row | Value | Filed | Recount | Tolerance | Result |
|---|---|---|---|---|---|
| E1 | GC2a commas: text, paragraph loci | 2459, 2242 | 2459, 2242 | exact | match |
| E2 | Last-gap table by class, 12 cells | tables.md | same | exact | match |
| E3 | Last-gap OR: pooled, A, B | 1.334566, 1.082173, 1.549551 | same | exact | match |
| E4 | One-earlier OR | 0.818225 | 0.818225 | exact | match |
| E5 | T418d2 gaps, strata, four cells | 19465, 7167, 345, 2309, 987, 13206 | same | exact | match |
| E6 | T418d2 crude and adjusted OR | 1.999168, 2.239800 | same | exact | match |
| E7 | ZL3b last-gap OR | 2.324084 | 2.324084 | exact | match |
| E8 | Label under the registered rule | undecided | undecided | exact | match |
| D1 | Last-gap null mean | 0.797397 | 0.798551 | 0.002332 | match |
| D2 | Last-gap 2.5% point | 0.653780 | 0.653599 | 0.002657 | match |
| D3 | Last-gap 97.5% point | 0.953078 | 0.962637 | 0.014429 | match |
| D4 | Last-gap upper p | 0.000100 | 0.000100 | 0.000300 | match |
| D5 | One-earlier upper p | 0.520448 | 0.532347 | 0.014969 | match |

`checks.csv` holds 593 comparisons. One fails, and it does not decide:
`results/t680/tables.md:52`, ZL3b continuing B one-earlier upper p, filed 0.255174, recount
0.268873, tolerance 0.013301.

A `Random(680)` replay of my own code reproduces all 96 draw-based figures to six decimals.

## Exact null

Under the exchange each class total is a Poisson-binomial, so the null needs no draws.

| GC2a comparison | Exact mean | Exact 2.5% | Exact 97.5% | Exact upper p | Filed upper p |
|---|---:|---:|---:|---:|---:|
| Last gap | 0.798644 | 0.653224 | 0.953052 | 1.0e-9 | 0.000100 |
| One earlier | 0.828087 | 0.680689 | 0.991454 | 0.5364 | 0.520448 |

## Differences from the filed text

1. **D5 depends on the seed.** The filed 0.520448 is 3.2 Monte Carlo standard errors below the
   exact 0.5364. Seeds 1 to 20 give 0.529 to 0.542 (`seeds.csv`), and 9 of them match. The
   tolerance is one estimator's error, though both numbers are sampled. A two-sample tolerance,
   √2 wider, would pass 18 of 20. D1 and D3 each pass 19 of 20, D2 and D4 all 20.
2. **The ZL3b one-earlier p in B is also low:** filed 0.255174, exact 0.2718, 3.7 standard
   errors. Neither p changes a reading.
3. **The ZL3b file-text comma count includes a comment.** tables.md has 2749. One of those
   commas is inside `<!funny o, @246;?>` at `ZL3b-n.txt:288`, so the text holds 2748.
4. **GC2a-n.txt marks no drawing breaks** (no `<->` or `<~>`). T680's rule of ignoring them
   therefore acts only on ZL3b.

D3's tolerance is wide because the ratio jumps near that point: seeds land on 0.953 or 0.963.

## Unstated steps

None of these is spelled out in T680's write-up or F765. Each was taken from the reviewed code,
then switched off alone. Point values for the continuing lines are below; `unstated.csv` has the
source of each.

| Convention switched off | GC2a last | GC2a one earlier | GC2a A | GC2a B | ZL3b last | Rows broken |
|---|---:|---:|---:|---:|---:|---|
| none | 1.334566 | 0.818225 | 1.082173 | 1.549551 | 2.324084 | none |
| drop a split first word | 1.382965 | 0.841175 | 1.327714 | 1.497093 | 2.118958 | E3 E4 E7 |
| vocabulary per language | 1.323653 | 0.844000 | 1.099474 | 1.529897 | 2.228136 | E3 E4 E7 |
| vocabulary skips edge words | 1.383091 | 0.841250 | 1.327835 | 1.497093 | 2.114798 | E3 E4 E7 |
| next line needs a kept first word | 1.358913 | 0.832746 | 1.248547 | 1.499029 | 2.073384 | E3 E4 E7 |
| four readable words | 1.324100 | 0.802071 | 1.104099 | 1.544173 | 2.288355 | E3 E4 E7 |
| drawing gaps left out | 1.334566 | 0.818225 | 1.082173 | 1.549551 | 2.309616 | E7 |
| only `$L` A and B pages | 1.327285 | 0.811788 | 1.062506 | 1.536661 | 2.312209 | E3 E4 E7 |
| `[a:b]` reads a | 1.334566 | 0.818225 | 1.082173 | 1.549551 | 2.278884 | E7 |
| `<%>`, `@`, `<$>` split paragraphs | 1.361967 | 0.811599 | 1.011383 | 1.610872 | 2.207223 | E3 E4 E7 |

The pooled GC2a last gap stays between 1.32 and 1.39 in every row, with exact p below 1e-8.
The label is undecided under each one. B's OR drops below 1.5 under three of them.

| T418d2 convention switched off | Gaps | Adjusted OR | Rows broken |
|---|---:|---:|---|
| none | 19465 | 2.239800 | none |
| right-word length bins 1-2, 3-4, 5+ | 19465 | 2.208251 | E6 |
| first gap left out | 22140 | 2.204241 | E5 E6 |
| lines with a drawing gap left out | 22501 | 2.194938 | E5 E6 |
| `[a:b]` reads a | 19451 | 2.362908 | E5 E6 |

Taken but not switched off:

- The T442b v101 table also decides which GC2a words are readable, so it moves eligibility and
  the vocabulary, not only the glyph class.
- The left class is read from the last glyph, with `ch sh cth ckh cph cfh` counted as one.
- p = (1 + draws at or above the observed value) / (1 + draws). The 95% points interpolate
  linearly between order statistics.

## How independent

- The blind pass (`scripts/t1304_blind.py`, `blind.txt`, commit dd9d354e) used T680's four
  result files, the F765 and F452 ledger rows and the IVTFF files.
- It matched the GC2a comma counts (2459, 2242) but not the odds ratios: GC2a 1.366 and 0.825,
  ZL3b 2.085. It also split words on `|`, which v101 uses as a glyph.
- T680's and T418's scripts, the write-ups they rest on and #283's comments were read after that
  commit. No reviewed script was imported or run.
- So the exact matches are fitted to the reviewed conventions, not an independent confirmation.
- Not rebuilt: the 20 planted controls, center.md's line-and-class group table and the chart.

## Run

Python 3.10.0, standard library, one process, below-normal priority, about 8 minutes.

```sh
python3 -I -B scripts/t1304_recount.py ~/Source/voynich-log/dl . results/t1304
```

It writes `checks.csv`, `recount.md` (all 24 comparisons), `toggles.csv` and `seeds.csv`.
Two runs wrote these four files byte for byte, both exiting 0. `plan.md` was pushed before any count.
