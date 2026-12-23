# T1287: independent recount of T599

## Verdict: supported

T599's numbers follow from its rule under the reviewed code's conventions. All 26 deciding values match,
and all 217 rows of `checks.csv` pass. T599's own verdict (refuted) follows from the recounted numbers:
labels' J 53.6% is below the null median 57.6%, herbal first words 7.3% against 49.5%. The list of split
labels (334 rows) is the same as T599's.

The draws use T599's seeds and, under its conventions, its pool order, so draw-based values reproduce it
rather than resample it.

## Blind pass

The pass pushed before reading any code (`recount.json`, column `blind` of `checks.csv`) did not match
on labels or pool sizes. Herbal first-word counts matched.

| Value | T599 | Blind |
|---|---:|---:|
| Label tokens | 964 | 1,103 |
| Label one-off types | 623 | 707 |
| Split | 334 | 365 |
| J | 53.6% | 51.6% |
| Null median | 57.6% | 56.8% |
| p | .963 | .994 |
| Running words | 32,280 | 32,319 |

The main cause is that T599's page pattern skips `fRos`, the Rosettes foldout (U1). With it kept, T599's
verdict would still be refuted on these numbers. This comparison is exploratory.

## Unstated steps

`unstated.csv` lists nine, with the reading of each and its effect. U1 and U2 move counts. U6 and U7 move
reported values that do not decide.

## One correction during the check

The first run of `t1287_check.py` failed one non-deciding row: first words, length-reweighted null
median, 45.3 against 46.9. `t1287_reviewed.py` listed step U7 but did not yet apply it. With it applied
the value is 45.26. No tolerance or deciding row changed.

## What ran

Each with `nice -n 10 python3.14 -I -B`, from the repository root. Data: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`,
byte-identical to the archive copy T599 read.

| Command | Exit |
|---|---:|
| `scripts/t1287_recount.py results/t1287` | 0 |
| `scripts/t1287_reviewed.py results/t1287` | 0 |
| `scripts/t1287_check.py results/t1287 results/t1287` | 0 |

All three were run a second time into a scratch folder. `cmp` found `recount.json`, `reviewed.json`,
`checks.csv` and both join lists identical.

## Text slips in T599

1. `results/t599/t599.md:39`: the single glyphs that stand alone 5 or more times are listed as `o y d s l`.
   `r`, `g` and `sh` do too, in both pools.
2. `results/t599/t599.md:20`, and `results/t599/plan.md` on labels and running text: "all running text" and
   the label set both leave out `fRos` (138 label tokens), and neither file says so.
3. `results/t599/t599.md:109`: the 12 dropped pages are said to have an unreadable glyph. Eleven first words
   carry a rare-glyph code (`@nnn;`) and one (f34v `ke'chdy`) an apostrophe. None has `?`. There are 129
   pages with `$I=H`; f65r has no paragraph locus, which gives 128.
