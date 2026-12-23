# T1308: recount of T330

**Verdict: supported.** All 30 deciding values match T330 and F339 under the reviewed parse.

`checks.csv` has 176 rows. 175 pass. The one failure is not deciding.

| Value (A+B) | T330 | Recount |
|---|---:|---:|
| Consecutive pairs | 3311 | 3311 |
| Same first glyph | 246 | 246 |
| Mean edit distance D | 3.154 | 3.1545 |
| D O/E | .940 | .9405 |
| D z | -2.3 | -2.43 |
| Identical openings | 15 | 15 |
| Identical O/E | 1.27 | 1.265 |
| Same glyph, different word O/E | .53 | .534 |
| Same glyph, different word z | -11.5 | -11.97 |
| 100% plant D z, mean of 20 plants | 6.3 | 6.22 |

The six T331 negative rows match, and none reaches |D z| 3.

## Failing check

`tasks.csv:331` (T330 rule): "identical-opening counts (expected 11.5)". The expected count under
the reviewed parse is 11.85, tolerance 0.249. T330's own table implies 15 / 1.27 = 11.8.
This row is diagnostic. It was added to the checks after the blind pass had given 11.52.

## Blind pass

`blind.json`. It would fail the exact counts: 3313 pairs, 237 same-glyph, D 3.203.
The difference is mostly one unstated step: T330 drops words with `?` or other non-letters and takes
the next word as the opening. See `unstated.csv` and `unstated_counts.csv`.

## Ran

Run from the worktree root with `nice -n 10 python3.14 -I -B`.

| Command | Exit | Note |
|---|---:|---|
| `scripts/t1308_recount.py OUT.json` | 0 | blind, twice, byte-identical |
| `scripts/t1308_reviewed.py OUTDIR` | 0 | twice; `reviewed.json` and `checks.csv` byte-identical |
| `scripts/t1308_unstated.py COUNTS.csv PLANT.csv` | 0 | twice, byte-identical; after the results, exploratory |

After the blind commit, `t1308_recount.py` was changed only to skip an empty language group.
A rerun matched `blind.json` byte for byte.

## Text slips and caveats

* `tasks.csv:331`: the expected count 11.5, above.
* `results/t330.md:14`: "100% of same-glyph pairs within two edits swapped apart" is not all of them.
  Pairs with no donor stay, and swaps make new close pairs. Over 20 plant seeds, 20 to 27 close
  pairs remain, against 88 before (`plant_left.csv`, exploratory).
* `results/t330.md:16` ("full planted guard") and `findings.csv:340` ("A full look-alike guard would
  have shown") carry the same overstatement. A truly complete guard was not planted. The verdict
  does not change: the partial plant already gives z above 3.
* `results/t330.md:13`: the 50% plant's z 1.5 is one plant draw. The mean of 20 is 2.26 (sd 0.42),
  still under 3.
