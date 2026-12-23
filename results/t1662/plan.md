# T1662 plan: independent recount of T1640

Issue #1265. Written and pushed before any count. Measure only.

## Order

1. Read the T1640 and T1615 `README.md` and `plan.md` and the two task rows. Nothing else of theirs.
2. Write `scripts/t1662.py` from those texts. Open choices go in [unstated.csv](unstated.csv).
3. Write `blind.csv`, commit and push.
4. Only then read T1640's code, rerun it unchanged on a copy, explain each blind difference, and write
   `checks.csv`.

Seen before this plan: the two reports and plans; the input files' line format; character counts of the
GC2a text; the key list of the T442b `GC` table; the input digests.

## Inputs

`dl/ivtff/GC2a-n.txt`, `dl/ivtff/IT2a-n.txt`, and the `GC` table of `results/t442/t442b_tables.json`
(data, not code). Digests match T1640's plan for the two transliterations. The table's committed digest is
`688e8b0a...`, as T1640's report says.

## Tolerances

| Kind of value | Tolerance |
|---|---|
| Counts, D, A and B mean ranks, twins in the direction, gate and pass labels | exact to the last printed digit |
| p, pass counts out of 20, unplanted counts, null values at least D, seed pass share | `4*sqrt(2*pbar(1-pbar)/n)` plus half the last digit, `pbar = (hits_t + hits_own + 1)/(2n + 2)`; for p and shares not at 0, 1 or the floor the two SE are taken separately |
| q95, q99 | `4*sqrt(2)*s` plus half the last digit, `s` the standard deviation of that quantile over my null seeds 0 to 99 (IT2a: over 100 seeds too) |
| Mean planted D, mean q99 over 20 copies | `4*sqrt(2)*sd/sqrt(20)` plus half the last digit, `sd` over my 20 copies |
| p over 100,000 orders | `4*sqrt(2*p(1-p)/100000)` plus half the last digit |

`n` is 1,000 for p and counts of null values, 20 for planted and unplanted counts, 100 for the seed share.
These are the draw counts T1640's texts state; if its code ran others, those are used.

## Deciding rows

GC2a, first lines dropped:

- pages (186), lines left (3,202), opening lines dropped (742);
- for each of `ch`/`sh`, `o`/`qo`, `t`/`k`: twin pairs, A, B, D, q95, q99, p, twins in the direction, result;
- for each pair: mean planted D, mean q99, planted passes, unplanted passes, gate;
- the call.

Every other number (IT2a, other readings, kept first lines, `p`/`f` shares, seed sweep) is checked and
reported but decides nothing.

## Verdict

supported if every deciding value matches within tolerance and the gates and call follow; refuted if one
fails its bar under T1640's own conventions, with a concrete case; undecided otherwise or if a check cannot
run. Where the blind run differs only through a step the texts leave open, T1640's convention decides, and
the rows are judged under it. The frozen-seed `o`/`qo` pass is one draw: q99 is judged by the rule above,
and the pass rate over seeds 0 to 99 is reported beside it.

## Runs

Python 3.14 standard library (`-I -B`), one process under `nice -n 10`. No set order is meant to matter; the
run is repeated under `PYTHONHASHSEED` 0 and 4 (`-B -s`) and the outputs compared byte for byte.
