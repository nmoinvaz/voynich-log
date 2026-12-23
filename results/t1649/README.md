# T1649: independent recount of T1632

**Verdict: supported.** T1632's numbers follow from its stated rule. All 24 deciding checks pass, the
gates are met and the call is `supported`. Two of the other 111 checks fail: two ZL3b stratum ratios
are off by one in the last printed digit.

As T1632 says, this shows that pages vary more than independent units would. It does not show a
change of scribal habit.

## Deciding values

| Value | T1632 | Recount |
|---|---:|---:|
| GC2a eligible pages / pages scored | 185 / 182 | 185 / 182 |
| GC2a units / df | 11,569 / 510 | 11,569 / 510 |
| GC2a chi-square | 1502.3 | 1502.3 |
| GC2a ratio | 2.946 | 2.946 |
| GC2a p | .0001 | .0001 (0 of 10,000) |
| GC2a null median | 1.000 | 0.999 |
| GC2a null 99th percentile | 1.155 | 1.146 |
| GC2a null largest | 1.271 | 1.279 |
| GC2a planted draws with p < .01 | 20 of 20 | 20 of 20 |
| GC2a planted ratios | 1.229 to 1.448 | 1.207 to 1.409 |
| GC2a permuted draws with p < .01 | 0 of 20 | 0 of 20 |
| GC2a permuted ratios | 0.851 to 1.092 | 0.884 to 1.107 |
| ZL3b pages scored / df | 180 / 503 | 180 / 503 |
| ZL3b chi-square / ratio | 1440.6 / 2.864 | 1440.6 / 2.864 |

The observed values match exactly. The draw-based ones come from the recount's own generators and
pass their tolerances. The tolerance on a lowest or highest of 20 draws is wide, about .24, so those
rows are a weak check.

`checks.csv` holds all 135 rows.

## Slips in T1632's files

| File and line | Printed | Should read | Source |
|---|---|---|---|
| `results/t1632/README.md:51`, ZL3b H B 2 ratio | 1.93 | 1.94 | 1.935252, also in T1632's `score_ZL3b.json` |
| `results/t1632/README.md:55`, ZL3b H B 3 ratio | 1.43 | 1.44 | 1.435132, also in T1632's `score_ZL3b.json` |

Neither ratio decides anything.

## Unstated steps

Read in T1632's code after the counts were pushed. `unstated.csv` lists each with its effect. None
changes a count or a verdict. The two that touch the data:

* T1632's reader skips `fRos`. It has 14 units, under the 20 a page needs.
* It reads `$H=@` on f115r as missing. So the README's `S B ?` is the recount's `S B @`.

## Where the recount departed from the stated rule

T1632's plan states how a permutation is drawn: a sort of 56 random bits per unit. The recount used
`random.shuffle` instead, and its own plan did not fix the method. Both draw uniform
permutations, so only single draws differ.

## Independence

* Before the counts were pushed (b399f1ea) I read what `plan.md` lists, and no t1632, t1606, t442 or
  t1600 script or log. I did not write T1632 or T1606.
* Exposure: I rendered GC2a in T1619, T1633, T1635, T1636, T1642 and T1647 through T1607's code. Before
  starting I had also seen a one-line note of T1632's result and its page-share leak.
* No rendering step came from memory. Reading `@NNN;` as one unit came from the data file, and `?`
  for an unmapped unit from T1606's plan.
* The first `checks.csv`, in b399f1ea, failed 4 rows. Two were the `S B @` label. The check script now
  takes T1632's reading of it.

## Commands

Mac mini, `python3.14`, standard library, one process, `nice -n 10`. `<scratch>` is an empty folder.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1649_recount.py ~/Source/voynich-log/dl results/t1649` | 0 |
| `python3.14 -I -B scripts/t1649_recount.py ~/Source/voynich-log/dl <scratch>/run2` | 0 |
| `cmp` of `recount_GC2a.json`, `recount_ZL3b.json`, `headers.json` between the two | 0 |
| `python3.14 -I -B scripts/t1649_check.py results/t1649` | 0 |

The two runs are byte-identical, under random hash seeds. In the first, something outside stopped the
process for about 23 minutes, which is why `run1.log` shows 1525.7 s at its last step.
