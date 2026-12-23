# T1208 · Independent recount of T621: supported

T621's numbers reproduce. All 137 checks pass under the conventions of the reviewed code, and F691
stands as written. The plan's documents do not fix the excess statistic, so it was taken from that
code. The published values confirm the computation, not the choice of statistic.

"Supported" refers to the recount. F691's own "refuted" (no line-end form beyond m) is unchanged.

| Check | Result |
|---|---|
| Counts in t621.md, the aii table and the audit table | all exact |
| Line and gap shares, z (reviewed seeds replayed) | 18 of 18 identical at the published digits |
| Each z against my 40 seeds, within 3 SD ([plan](plan.md)) | 18 of 18 |
| ch line share | +9.55 points under the reviewed seed |
| Screen calls, F691's numbers, the README's @175; and @243; statements | all match |
| Altered m count and z (negative control) | both fail, as required |

All rows with file:line are in [checks.csv](checks.csv). Full tables are in [recount.md](recount.md).

## How draw-dependent the headline values are

The reviewed code centers each share on the mean of 500 shuffles. The mean can be computed exactly,
so +9.55 belongs to one seed.

| Value | Published | Exact mean | My 40 seeds, mean | SD | Range |
|---|---:|---:|---:|---:|---|
| ch line share, points | +9.55 | +9.47 | +9.46 | 0.10 | +9.25 to +9.64 |
| ch line z | 4.56 | 4.55 | 4.58 | 0.19 | 4.20 to 4.99 |
| m line share, points | +14.06 | +14.06 | +14.05 | 0.02 | +14.01 to +14.09 |
| m line z | 34.85 | 34.29 | 34.73 | 1.32 | 31.93 to 37.20 |
| m gap z | 2.40 | 2.52 | 2.52 | 0.10 | 2.35 to 2.85 |

No screen call changes on any of the 40 seeds. ch comes within 0.01 of the z 5 cutoff on one.

## Unstated steps

Judged under the reviewed convention. The effect is that of switching this one step to the other
reading, on exact moments ([unstated.csv](unstated.csv)). Shares are in points.

| Step | Reviewed convention | Effect of the other reading |
|---|---|---|
| Line-final word | last word that passes the filter | last token: 12 counts move; ch 8,844 inner, 670 line |
| Word before a gap | kept word with `<->` before the next kept word | adjacent only: 6 counts move; ch 8,840 inner, 178 gap |
| `<~>` | deleted, so its two sides join | split: 6 counts move; planted @175; z 29.45 to 28.97 |
| Excess and smoothing | observed less (inner count + .5) / (inner n + .5 x alphabet) | plain position share: m +14.06 to +9.69, ch +9.47 to +4.78, m gap z 2.52 to 0.89 |
| Heads with no inner word | left out of the position's total | kept: m +11.26, ch +6.14 |
| Centering | mean of the 500 shuffles | exact mean: ch +9.55 to +9.47 |
| SD of the shuffles | population | sample: z x 0.999 |
| Planting 10% | one uniform draw per line word | exact tenth: 7 counts move |
| Seeds | Random(621) for data; 6210 to 6215 per table; all heads shuffled in first-seen order | other seeds change the control counts, z and +9.55 |

No single switch changes a screen call for m or ch.

## How independent

- [plan.md](plan.md) was pushed first. It lists what I had read, including findings rows F382 and
  F383 and my notes on how earlier reviewed readers parse ZL.
- The blind counts ([blind/](blind/recount.md), commit ada2434a) were pushed before any script was
  opened. m, @175;, @243;, the aii table and the audit table already matched. ch and sh did not
  (8,846 / 670 / 178 against 8,838 / 674 / 180). The first two rows above explain the whole gap.
- The blind shares did not match (m +9.76, ch +4.82). The excess definition, the control seeds and
  the planting rule are fitted from the reviewed code.
- The final script imports nothing from the reviewed task. It has its own reader, statistic and
  exact moments.

## Reproduce

Python 3.10.0, standard library, one process at below-normal priority. Two full runs gave
byte-identical recount.md, recount.json, checks.csv and unstated.csv, all exit 0.

```sh
python3 -I -B scripts/t1208_recount.py DL results/t1208
python3 -I -B scripts/t1208_compare.py DL . results/t1208
```

DL holds `ivtff/ZL3b-n.txt`.
