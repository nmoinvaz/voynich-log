# T1584 plan: do the rho calls change when tied ranks are averaged?

Written before any run. Correction check on counting code. Recorded calls are not changed.

## Method

`scripts/t1584_run.py READING RANKS PRODUCER` runs one producer unedited.

- READING `logged`: `vx.py` is rewritten in memory so letters inside `{...}` are deleted, as before
  T155. READING `committed`: the files as they stand.
- RANKS `original`: `t063_two_processes.rank` as committed. RANKS `average`: the module's `rank` is
  replaced by one that gives tied values their mean rank. `spearman` looks `rank` up in the module
  at call time. A producer that imports the name `rank` gets the replacement, because the swap is
  made before the import.
- T063 is run by executing its `__main__` block inside the imported module, so the swap applies.
  The others run through `runpy` as `__main__`.
- `scripts/t1584_run.py check` tests the swap first: on a vector with ties the two spearman values
  must differ, on a vector without ties they must agree, and every producer's `spearman` must be the
  swapped module's.

`scripts/t1584_all.py` runs the check, then every producer under both readings and both rankings
with `PYTHONHASHSEED` 0 to 4. `scripts/t1584_rows.py` then compares the outputs across seeds and
writes rows.csv and checks.csv. A first draft ran seeds 0 and 1 for the two slower producers. They
take about 10 s, so all five seeds are run. The draft also failed at import, because
repeat_screen.py reads `sys.argv` when imported; the wrapper now sets it first. No count had run.

Command for one run, from the worktree root:

    env PYTHONHASHSEED=K nice -n 10 python3.14 -B -s scripts/t1584_run.py logged original PRODUCER

The producer is called as `PRODUCER.py ~/Source/voynich-research x x ~/Source/voynich-log/dl`, which
is the command that reproduces its logged numbers. The logged file of each is below.

## Producers, findings, bars and calls

| Producer | Logged file | Finding | Bar on rho | Call |
|---|---|---|---|---|
| t063_two_processes | results/t063.md | F056 (T063) | one process: rho > .3 and p < .01 in A and B; independent: abs(rho) < .1 | undecided |
| t066_stream | results/t066.md | F062 (T066) | each of A and B exceeds all 5 languages by >= .2 | supported |
| t075_s_d | results/t075.md | F073 (T075) | Latin positive difference >= .2 and negative < .2, else control-failed | control-failed |
| t076_m_n | results/t076.md | F074 (T076) | the same | control-failed |
| t077_surplus | results/t077.md | F075 (T077) | rho <= -.4; Latin positive must reach it, negative must not | control-failed |
| t086_087_line_shape | results/t086_087.md | F085 (T087) | gap >= .3 and rho of gap against bin > .5 | refuted |
| t091_page_tradeoff | results/t091.md | F088 (T091) | partial rho <= -.3 and p < .05 | refuted |
| t095_100_battery | results/t095_100.md | F094 (T097) | chant word rho >= .30 shares; <= .10 does not | supported |
| t101_104 | results/t101_104.md | F100 (T103) | re-cut Latin >= .40: rho is no melody sign; all <= .15: it is | supported |

F084 (T086), F092, F093, F095 to F099 (T095, T096, T098 to T102) and F101 (T104) come from the same
scripts but use no rank. Their columns must be identical under both rankings.

t068_naibbe.py and t150_read.py are left out, as the issue says.

## Decision rule

- Each producer is first reproduced with the original ranks under the logged reading. A producer that
  does not reproduce is stopped and reported.
- Counts and rho must match the logged value to its last printed digit.
- A permutation p matches within 4 SE of the difference plus half its last printed digit, with 2,000
  draws in each run (T063 and T091 code). At 0, 1 or 1/2001 each SE comes from
  pbar = (hits_a + hits_b + 1)/(n_a + n_b + 2).
- Where a value varies over hash seeds 0 to 4, the spread is reported and judged.
- **Supported** if no call crosses its own bar under average ranks. **Refuted** if at least one does,
  naming it. Undecided if a check cannot run.

## Tolerances of the p rows

| Row | Logged p | Tolerance |
|---|---:|---:|
| T063 A | .135 | .0437 |
| T063 B | .060 | .0305 |
| T091 | .854 | .0452 |

## Deciding rows

Every rho and p named in the bar column above, for each finding in the table, under the logged
reading. The committed reading is reported beside it and decides nothing.

## Change after the first full run started

Under average ranks T076's plain-Latin control has a vector tied throughout, so the producer's
`spearman` divides by zero and the script stops. In the average arm only, the wrapper now returns
nan for such a pair and lets the producer finish. Such a rho is reported as undefined, and no bar
on it counts as reached. No other rule changes.
