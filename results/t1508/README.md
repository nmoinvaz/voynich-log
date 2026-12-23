# T1508: recount of T740

[Plan](plan.md) · [Checks](checks.csv) · [Blind checks](checks_blind.csv) · [Unstated steps](unstated.csv)

**Supported.** Under the reviewed code's conventions all 283 deciding values match, both readings
pass the gate and the call is mixed. 170 of 171 other values match. The one failure is a figure in
T740's README, a diagnostic that decides nothing.

| Final lines, all pages | Reading | Marks | Gaps | Expected | Ratio | 95% interval | Gate | Unthinned |
|---|---|---:|---:|---:|---:|---|---:|---:|
| T740 and recount | ZL | 329 | 3619 | 295.63 | 1.113 | 1.012 to 1.214 | 20/20 | 0 |
| T740 and recount | GC | 379 | 4276 | 329.63 | 1.150 | 1.052 to 1.250 | 19/20 | 2 |
| Blind pass | ZL | 334 | 3646 | 298.70 | 1.118 | 1.016 to 1.220 | 20/20 | 0 |
| Blind pass | GC | 386 | 4328 | 334.29 | 1.155 | 1.059 to 1.254 | 19/20 | 0 |

The 120 full-precision values in score_ZL.json and score_GC.json also agree, to 1e-9.

## Blind pass

The plan and the blind pass were pushed before any code was read. The blind pass matches 119 of 283
deciding values, so it fails the rule as a recount of T740's numbers. Its gate passes and its call
is mixed. The differences come from parse steps that the reports do not state.

The reports did not state the whole rule, so the script docstrings were printed before the plan.
They state no parse step. The T735 inventory counts were in view before the blind pass. The plan did
not tune to them, and the blind frame is 4130 lines against T735's 4119.

The loader files have no commit since T740 was logged, and they keep the letters inside {...}.
The logged values and the committed loader's values are therefore the same.

## Unstated steps

unstated.csv gives each step with the headline values when that step alone is read the blind way.

| Step | Deciding failures if read blind |
|---|---:|
| fRos is outside the frame | 102 |
| Apostrophes stay in a word and make it unreadable; <@..> tags are removed | 86 |
| GC2a is converted with results/t442/t442b_tables.json | 70 |
| An @ locus starts a paragraph | 34 |
| Pages are taken in name order | 0 |
| Unthinned gate copies get new placements | 0 |
| The exchange check counts each group as the first slots of its page | 0 |

The last three change only draws. The word count, the random streams and the percentile rule were
read the same way blind. No value depends on set order, so hash seeds were not varied.

## Failing check

- results/t740/README.md:28 gives the largest gap between exchange and hypergeometric means as 0.19
  marks. It is 0.29: ZL middle lines, 1636.05 against 1635.76 (results/t740/tables.md). The recount's
  simulation gives the same 0.29. The code's own check, six standard errors per group, still passes.

## Run

Python 3.14 standard library, one process at nice 10, from the worktree root. All exit 0.

```sh
nice -n 10 python3.14 -I -B scripts/t1508_count.py ~/Source/voynich-log/dl results/t1508/blind.json
nice -n 10 python3.14 -I -B scripts/t1508_recount.py ~/Source/voynich-log/dl results/t1508
```

Each was run a second time into <scratch>. blind.json, recount.json, checks.csv, checks_blind.csv
and unstated.csv are byte-identical under cmp.
