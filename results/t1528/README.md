# T1528: recount of T692 (items 6 and 10 by hand)

## Verdict: supported

All 276 compared values match, including the 76 deciding ones. Every printed value of T692 also reproduces to its last
printed digit under T692's code conventions. The gate outcomes follow (no hand passes item 6's gate in either reading),
and so does the call: item 6 untestable, item 10 descriptive only.

| ZL3b | hand 1 | hand 2 | hand 3 | pooled |
|---|---:|---:|---:|---:|
| item 6 peak | +.026 | +.072 | +.046 | +.053 |
| item 6 z0 | 2.6 | 4.9 | 4.1 | 7.12 |
| half plant found, of 20 | 0 | 1 | 0 | |
| full plant found, of 20 | 3 | 2 | 4 | |
| item 10 | .778 (A) | .822 (B) | .751 (A), .803 (B) | .777 |

No false positive in 20 unplanted texts in any group.

The values are those of the committed loader. It is the loader that ran when T692 was logged: letters inside {...}
are kept.

## The blind pass

`blind.json` was committed before T692's code was read. It matched the line, word and page counts (hand 2 had 6 words
more) and item 10. It did not match item 6: T692's plan does not say that lines with a drawing gap are left out, or
that pairs stay inside a paragraph. The blind pairs were 26,158 against 19,984, and hand 1's peak was +.005 against
+.026. No hand passed the gate in the blind pass either. The verdict above is judged under the code's conventions
(`unstated.csv`).

## What ran

Python 3.14, standard library, one process, nice 10. `<dl>` is the data folder, `<out>` a scratch folder.

| Command (from scripts/) | Exit | Note |
|---|---:|---|
| `python3 -I -B t1528_recount.py <dl> blind.json` | 0 | blind pass, about 11 min |
| `PYTHONHASHSEED=0 python3 -B -s t1528_conv.py <dl> conv.json` | 0 | about 8 min |
| `PYTHONHASHSEED=1 python3 -B -s t1528_conv.py <dl> conv2.json` | 0 | byte-identical to conv.json |
| `python3 -B -s t1528_checks.py conv.json <dl> .. ../results/t1528` | 0 | run on both, checks.csv identical |
| `python3 -B -s t1528_unstated.py <dl> conv.json ../results/t1528` | 0 | run on both, unstated.csv identical |

Item 6 on the real hands runs the 1,000 permutations with T692's generator, so z0 and peak are the same numbers. The
600 gate texts use the exact permutation mean and variance instead. Their plant shares, added peaks and texts are
identical to T692's (exact peak equal in 20 of 20 runs for every group and kind), and the detection counts agree.

The plan's tolerances are wide for some rows (item 10 values about .012 to .017). No row needed them: the printed
digits agree.

## Unstated steps

See `unstated.csv`. The ones that move a result are the gap-line and paragraph rules of item 6. Next are the pairing of
a word past the upper line's end and the fifth taken by glyph offset. The loader steps set the line and word counts.

## Text slips in T692's files

1. `results/t692/plan.md:22` says "Hand 4 has no paragraph lines". ZL3b has 100 paragraph loci on $H=4 pages: 11 on
   fRos and 89 on pages with no $L. The loader drops both (`scripts/t328_gap_junction.py:12`).
2. `results/t692/plan.md:80` gives 1,000 bootstrap draws for item 6. The code runs 500 (`scripts/t692_score.py:13`).
3. `results/t692/plan.md:37` and `score_tables.md` give item 10's threshold as .777. The code uses .776788
   (`scripts/t692_score.py:13`). No flag changes.
4. `results/t692/plan.md:123` and F804 (`findings.csv:805`) say a hand holds a third of the pairs. Hand 1 holds 4,531
   of 19,984 (23%); hands 2 and 3 hold 36% and 38%.
5. `results/t692/score_tables.md:24` and `:50`: the window SD .046 is layout B's, while the value in that row is layout
   A's (A's SD is .032 and .031). Rows `:21` and `:47` show .042, B's, beside A's value. The column is also the SD of
   every 25th window, not of the 200 drawn windows (`scripts/t692_score.py`).
6. F804 says every hand with 10,000+ words in a layout sits at its layout's pooled end-lock value. Hand 2 reads .822
   against B's pooled .810.
