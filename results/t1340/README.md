# T1340 · Independent recount of T653 (issue #943)

**Verdict: supported.** From the plan, README, tables.md, the task row and F732, a runner who did not write T653 rebuilt the three
readings and reproduced every count in `tables.md` exactly (189 of 189 checks pass). The six interval bounds differ from the published
ones by 0.011 to 0.042 point, inside the tolerance of 0.115 to 0.160. The calls follow: pooled gap +1.148 points, `as reliable`;
all six shares within 20% of T632, largest relative change +18.65% for t in B.

## Acceptance

| Criterion | Result |
|---|---|
| plan.md committed before any check | yes, `Plan T1340 recount of T653`, pushed before the first script |
| Exact counts match exactly | yes: inventory 24/24, position coverage 30/30, agreement counts and percentages 27 rows, secondary 18 rows x 5 fields (open/total, shares, relative change, within 20%) |
| Draw-based values within 4 SE + half a printed digit | yes, 6 of 6 (table below) |
| Calls follow | A, B, pooled all `as reliable`; secondary all `yes` within 20%; largest change +18.65% t B |
| checks.csv with failing cases as file:line | 0 failing; every row carries its `results/t653/tables.md:N` line |
| README with verdict and unstated-steps table | this file and `unstated.csv` |
| Two runs byte-identical | yes: `checks.csv`, `recount.json`, `recount.md`, `toggles.csv`, `negative.txt`, `fitted.txt` |

## Values

| Section | Published first / rest | Own first / rest | Gap | Pub low / high | Own low / high | \|d\| low / high | Tolerance low / high |
|---|---|---|---:|---|---|---|---|
| A | 802/808, 4241/4328 | same | +1.268 | +0.570 / +1.929 | +0.559 / +1.958 | 0.011 / 0.029 | 0.119 / 0.131 |
| B | 1054/1068, 8039/8230 | same | +1.010 | +0.048 / +1.959 | +0.035 / +1.993 | 0.013 / 0.034 | 0.157 / 0.160 |
| AB | 1856/1876, 12280/12558 | same | +1.148 | +0.473 / +1.766 | +0.487 / +1.808 | 0.014 / 0.042 | 0.115 / 0.119 |

SE_own is the standard deviation of each bound over 50 repeats of the 2,000-draw bootstrap (0.020 to 0.028 point); SE_target is taken
equal. The issue's two-decimal values (A +1.27, +.57 to +1.93; B +1.01, +.05 to +1.96; pooled +1.15, +.47 to +1.77) agree with
the table.

## Other checks

- ZL against itself: 3939/3939 and 29788/29788, as published.
- Opening control: 5% planted in 20/20 trials gives -5.001 in every trial (published -5.001 / -5.001), all 20 drop by at least 4 points.
- Any-position control: 20/20 trials stay within 2 points (own -0.865 to +0.601, published -0.836 to +0.429; draw-based, descriptive).
- The alignment reader and the gap rule give a different token sequence on 6 ZL lines, the first at f34r.4, as published.
- Synthetic fixtures (missing position, unequal length, multiletter initial, known gap) give the expected counts; the known gap is -10.000.
- Negative control: four planted changes (A first numerator -1, A low +0.5, B t test opening +1, B equal +1) make 9 checks fail (`negative.txt`).

## Unstated steps

See `unstated.csv` (measured toggles in `toggles.csv`). Two conventions were fitted after the blind pass and are not independent
confirmation:

1. T632 reference shares take the first readable word as the line opening. The blind pass took the first word and missed A ch
   (71/1886 against 79/1886), B y (348 against 349) and B ch (55 against 58). The three samples keep position 1, which is what
   `tables.md` shows. The plan's item 11 said "first word" for all four; it was wrong for the reference.
2. The bootstrap draws pages in ZL file order with `rng.choices(range(n), k=n)`. Under it, all six bounds equal the published ones
   to 3 decimals (`fitted.txt`). The judged run (name order, `randrange`) is within tolerance without it.

Tolerance, deciding rows and the verdict rule were fixed in `plan.md` before any count. Nothing in the verdict changes under any
toggle: the pooled call is `as reliable` in all ten.

## How independent

- Written without importing or running `scripts/t653*.py`, `t442_ivtff.py`, `t632_shares.py` or `t637_openings.py`.
- Blind pass (`blind/`) matched every primary count and all 18 sample rows of the secondary table; only the 3 reference counts above differed. It was committed
  before I read `scripts/t653_agreement.py`; I read that only to fill the unstated-steps table.
- Read besides the allowed sources: `results/t637/plan.md`, `results/t442/plan.md`, `sources.md`, the GC table in
  `t442b_tables.json` (GC's units to EVA; the task row calls it "T637's adapter") and the word-agreement table of `t442b_map.md`. My
  notes from earlier recounts supplied the `fRos` and `[a-z]` conventions.
- Solver commit `73d38a1c` recorded, not built (stdlib task).

## Files

- `scripts/t1340_recount.py DL WT OUT [--set k=v]` (reads the three transcriptions; ~6 s without the SE repeats)
- `scripts/t1340_compare.py DL WT OUT` (judged run, checks, toggles, negative control; ~100 s)
- `plan.md`, `checks.csv`, `unstated.csv`, `toggles.csv`, `negative.txt`, `fitted.txt`, `recount.md`, `recount.json`, `blind/`

```sh
python3 -I -B scripts/t1340_compare.py ../../voynich-log/dl/ivtff . results/t1340
```
