# T1417: recount of T072

**Verdict: supported.** All 29 deciding rows pass under the reviewed code's conventions. A meets the
3x bar, B does not, so F067 stays refuted.

| Group | Space | Pairs (T072 / recount) | Excess (T072 / recount) | R (T072 / recount) |
|---|---|---:|---:|---:|
| A | clear | 793 / 793 | +0.113 / +0.091 | 0.08 / 0.065 |
| A | uncertain | 793 / 793 | +0.479 / +0.482 | 0.34 / 0.344 |
| B | clear | 1,614 / 1,614 | +0.221 / +0.210 | 0.14 / 0.129 |
| B | uncertain | 1,614 / 1,614 | +0.581 / +0.578 | 0.36 / 0.354 |

Ratios: A 4.2 / 5.30, B 2.6 / 2.76. The recount values are means over 2,000 draws.

## Limits

* T072 draws the clear pairs once and shuffles 5 times. The tolerances on its clear values are
  therefore wide: ±0.100 on A's clear excess and ±5.86 on A's ratio. Those rows test little. The
  exact replay below is the tighter check.
* Exploratory: over 4,000 runs with one subsample and 5 shuffles each, the 3x bar is met in 3,993
  for A and 759 (19%) for B. "B does not" holds on average (2.76x) but not on every draw.

## What ran

    python3.14 -I -B scripts/t1417_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt   # exit 0, twice
    python3.14 -I -B scripts/t1417_check.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt results/t1417   # exit 0, twice
    cd scripts && python3.14 -I -B t072_uncertain.py ~/Source/voynich-research x x ~/Source/voynich-log/dl   # exit 0

All under `nice -n 10`. Repeated runs were byte-identical. The last command ran after the blind
counts were pushed and printed results/t072.md's table exactly. `run.log` also holds a seeded replay
of T072's draws by the recount's own code, which gives the same pairs, excesses and R.

## Blind pass

`blind_run1.txt` did not match: 803 and 1,630 pairs with `{...}` letters kept, 799 and 1,626 with
them deleted. After reading the code, three parsing differences remained beyond the planned
variants, and the check script was corrected for them: fRos is left out, `<~>` is removed rather
than breaking the chain, and every `<...>` tag is removed (the blind parser left `<@H=n>` in place,
a fault of the recount). Tolerances and deciding rows did not change.

## Loader

T072's script deletes `{...}` letters itself (scripts/t072_uncertain.py:24). With the letters kept
the pairs are 789 (A) and 1,611 (B), so the logged counts need the deletion and are judged under it.
The kept values are the `braces` rows of `unstated.csv`; the calls do not change. The shared loader
scripts/vx.py keeps the letters but reads commas as periods, so it cannot build these groups.

## Unstated steps

Judged under the reviewed convention. Values for each alternative are in `unstated.csv`.

| Step | T072's convention | Effect of the alternative |
|---|---|---|
| Loci | paragraph lines only | all loci: 800 and 1,627 pairs |
| fRos | left out (folio pattern needs a number) | included: B 1,617 pairs |
| `{...}` | deleted | kept: 789 and 1,611 pairs |
| `<->` / `<~>` | clear space / removed | both break: A ratio 4.86, B 2.72 |
| Apostrophes, `@nnn;` | word rejected | accepted: 799 and 1,623 pairs |
| Glyphs | ch sh cth ckh cph cfh are one | single characters: A R 0.05 and 0.28, B 0.11 and 0.31 |
| Clear sample | one, seed 2 | see Limits |
| Shuffles | 5, seeds 0 to 4 | covered by the tolerance |
| Baseline | first glyphs shuffled within the group | T071 shuffles words within pages; not quantified |
| Within-word MI | all adjacent pairs of the language | the T071 row says "same pair cells" (tasks.csv:72) |
| Line ends | no pairs across lines | T071 joins a page's lines; not quantified |

No alternative in `unstated.csv` changes either call.

## Text

No numerical slip in results/t072.md or F067. F067's "B's clear spaces alone still show R 0.14,
above every language" agrees with results/t071.md (highest 0.09, Italian).

The report calls its statistic T071's R, but the baseline and the pairs differ from T071's (rows
`baseline` and `lines`). The T071 row's "(same pair cells)" has no counterpart in
scripts/t071_stream_cut.py:10-11, which uses all within-word pairs.
