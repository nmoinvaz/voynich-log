# T894 · Independent recount of T874's second-to-last m

**Refuted as committed in [plan.md](plan.md), ZL3b only. Reproduced exactly under one reading chosen
afterward.** The committed plan treated ZL's bracket and brace markup as unreadable and dropped whole
lines. That leaves ZL3b with 2,907 lines against 3,580 recorded. IT2a passes every check under the
same reading. Once `[a:b]` resolves to `a` and `{..}` keeps its letters, every row, every count and
both SHA256 preflight hashes match. T874's numbers stand; its written rule did not say how to read
that markup.

The first-alternative reading was picked after the mismatch, so it is exploratory. T442's loader
(`scripts/t442_ivtff.py`, docstring, read after the recount) documents the same convention.

## Checks (recount, `scripts/t894_recount.py`, standard library only)

| Check | Committed reading | First-alternative reading (exploratory) |
|---|---|---|
| Controls (toys, permutation enumeration, end-mutation) | 12 of 12 pass | same |
| IT2a all and clean: X, lines, earlier m, earlier slots, rates, expected X, p | pass, 2 of 2 rows | pass |
| ZL3b all: X, lines, earlier m, earlier slots | **fail**, 56, 2,907, 116, 16,647 | pass, 68, 3,580, 157, 20,770 |
| ZL3b clean: X, lines, earlier m, earlier slots | **fail**, 28, 1,395, 50, 7,001 | pass, 32, 1,689, 61, 8,599 |
| Expected X and upper p to 3 figures | ZL3b fail; IT2a pass | 4 of 4 rows pass |
| Preflight lines and interior m | ZL3b fail; IT2a pass | pass |
| Preflight SHA256 | ZL3b none of 16 variants; IT2a matches | both match |

Recount values under the first-alternative reading:

| Reading | Sample | X | Lines | Earlier m | Earlier slots | Expected X | Upper p |
|---|---|---:|---:|---:|---:|---:|---:|
| ZL3b | all | 68 | 3,580 | 157 | 20,770 | 38.4 | 1.35e-7 |
| IT2a | all | 72 | 3,763 | 176 | 21,443 | 42.3 | 2.76e-7 |
| ZL3b | clean | 32 | 1,689 | 61 | 8,599 | 20.1 | 1.29e-3 |
| IT2a | clean | 61 | 3,162 | 130 | 18,073 | 34.1 | 2.04e-7 |

All 7,343 lines match `results/t874/margins.csv` by page, line number, interior count and interior m
(`compare.log`). The exact expectation (Fractions) and the Fraction tail agree with the float tail.
The hash matches only with the repr or str of the sorted list, an int line number, and n-1 taken from
the interior count. The plan fixes none of these, so the variant is named, not counted as a failure.

## Failing cases (committed reading)

673 ZL3b lines carry `[a:b]`, `{..}` or both and are dropped whole. All are listed with file and line
in [line_diff.csv](line_diff.csv) (rows `strict,only_in_T874`). Examples:
`ZL3b-n.txt:6391` (f100r.13, `[r:s]orary`), `ZL3b-n.txt:6392`, `ZL3b-n.txt:6404`, `ZL3b-n.txt:6441`.
Lines with `?`, `@NNN;` or `'` stay excluded in every reading, matching T874.

## fRos

With the rosette page `fRos` added, ZL3b gains three lines: `ZL3b-n.txt:5423` (fRos.139),
`ZL3b-n.txt:5425` (fRos.141) and `ZL3b-n.txt:5429` (fRos.144), none with an interior m. Lines 3,583,
earlier slots 20,774 (clean 1,691 and 8,601), and the preflight hash fails. X, interior m, expected X
and p are unchanged. T442's page set leaves `fRos` out, and that is what matches T874.

## Reading T874's scripts (after the recount)

* No set iteration reaches output: samples are lists in file order, margins are `sorted`, the
  distribution is an integer convolution (`scripts/t874_gate.py:50`, `scripts/t874_score.py:15`).
* End removal is `words[1:-1]` (`scripts/t874_gate.py:34`); the `--mutate=end` fault keeps the last word.
* Page set is `$L` in A or B from the `ZL3b` headers, locus type starting with `P`, over pages that
  T442's reader matches (`f\d+[rv]\d?`, `scripts/t442_ivtff.py:19`), so `fRos` is out. My recount read
  each file's own `$L`; the result is the same for IT2a.
* Clean sample tests commas and `<->`, `<~>` after comments and brackets resolve; my raw-text test gave
  the same set (0 disagreements).
* `<->` and `<~>` both split words, as the recount did.

## Limits

* No Monte Carlo is involved in the recount: expectation and tail are exact.
* T874's gate and trials were not rerun; only the preflight, score and margin rows were recounted.
* `scripts/t894_recount.py` run without `--norm` writes `checks.csv` and `lines.csv`, replacing the merged table,
  so rename them first.

## Replay

```sh
nice -n 10 python3 -I -B scripts/t894_recount.py dl/ivtff results/t894 --norm=firstany
nice -n 10 python3 -I -B scripts/t894_recount.py dl/ivtff results/t894 --norm=firstany --fros
nice -n 10 python3 -I -B scripts/t894_compare.py results/t894 results/t874/margins.csv results/t894/line_diff.csv
```
