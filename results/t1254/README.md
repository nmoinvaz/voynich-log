# T1254: does T494 reproduce on a replay of its own scripts?

**Verdict: supported** for the replayed scope. Every decisive comparison in [plan.md](plan.md) holds. No mismatch.

- `control.jsonl`, `measure.jsonl`, `measure_poured.jsonl`, `grid_none.jsonl` and the whole mix grid are byte-identical.
- All 40 fully replayed count rows are byte-identical. The other 152 cells equal T494 at draw 0.
- The tolerance k* and first failing k match for the mix at all three restart levels, and for count errors at
  paragraph and page restart.
- All control, segmenter error and seed disagreement numbers in F793 match.
- T494's report and graph, rebuilt from the replayed rows (old rows for the draw-0 cells), are byte-identical.

**Not replayed at 20 draws:** k* for count errors at line restart (>=20) and for shift errors at all three levels
(>=20). Those 128 cells (and count paragraph k = 20, count page k = 10, 20) were checked at draw 0 only.

F793's check column already records a rerun on the coordinator Mac, identical too. So this is not the first rerun,
though the issue says the ledger holds none.

No solver is called, and none was built (`git log -1 -- solver`: 73d38a1c). No T494 script was patched.

## Commands and exit codes

From the worktree root:

| Command | Exit |
|---|---:|
| `scripts/t1254_time.py REPO BIBLES DL` (plan timing, three runs) | 0 |
| `scripts/t1254_run.sh` (phases below) | 0 |
| `scripts/t1254_compare.py REPO BIBLES scripts DL SCRATCH` | 0 |

REPO = `~/Source/voynich-research`, BIBLES = `~/Source/voynich-log/dl/bible`, DL = `~/Source/voynich-log/dl`,
SCRATCH = an empty temporary folder. Python runs as `uv run -q --no-project --with numpy python -I -B`.

| Phase of `t1254_run.sh` | Exit | Wall s (2 workers) |
|---|---:|---:|
| control | 0 | 136 |
| measure | 0 | 17 |
| grid_none | 0 | 317 |
| grid_count_A | 0 | 171 |
| grid_count_B | 0 | 364 |
| grid_shift_A | 0 | 0 |
| grid_shift_B | 0 | 0 |
| grid_mix_A | 0 | 420 |
| grid_mix_B | 0 | 838 |
| grid_count_A_draw0 | 0 | 13 |
| grid_count_B_draw0 | 0 | 25 |
| grid_shift_A_draw0 | 0 | 22 |
| grid_shift_B_draw0 | 0 | 43 |
| grid_mix_A_draw0 | 0 | 0 |
| grid_mix_B_draw0 | 0 | 1 |

The chain took 2,367 s of wall time, about 78 min of process time. The plan estimated 55 min: cells ran slower than
the 17.9 s timed beforehand.

## Outputs

`replay/control.jsonl` and `replay/grid_mix.jsonl` are over 100 kB and not committed; their hashes are in
`replay/texts.sha256` and equal the committed T494 copies. `t472` is a relative link to `results/t472`.

## Every compared number

Written by `scripts/t1254_compare.py`.

### Files

| File | Old bytes | Replay bytes | Result |
|---|---:|---:|---|
| control.jsonl | 258195 | 258195 | byte-identical |
| measure.jsonl | 54652 | 54652 | byte-identical |
| measure_poured.jsonl | 5113 | 5113 | byte-identical |
| grid_none.jsonl | 42573 | 42573 | byte-identical |
| grid_mix.jsonl | 174281 | 174281 | byte-identical |

### Grid rows

| Kind | Rows fully replayed | byte-identical | Rows at draw 0 | draw 0 equal |
|---|---:|---:|---:|---:|
| count | 40 | 40 | 56 | 56 |
| shift | 0 | 0 | 96 | 96 |
| mix | 96 | 96 | 0 | 0 |

### Control and part B numbers

| Number | T494 | Replay | Equal |
|---|---:|---:|---|
| control: identical | 192 | 192 | yes |
| control: total | 192 | 192 | yes |
| control: cells_detected | 24 | 24 | yes |
| control: cells | 24 | 24 | yes |
| control: new_draws_pass | True | True | yes |
| control: new_draws_min | 20 | 20 | yes |
| control: ok1 | True | True | yes |
| Naibbe, T423's run: n | 10 | 10 | yes |
| Naibbe, T423's run: unit | 8.138 | 8.138 | yes |
| Naibbe, T423's run: count | 6.783 | 6.783 | yes |
| Naibbe, T423's run: shift | 1.355 | 1.355 | yes |
| Naibbe, T423's run: word | 6.472 | 6.472 | yes |
| Naibbe, T423's run: m | 0.8334 | 0.8334 | yes |
| Naibbe, T423's run: sym | 6.77 | 6.77 | yes |
| Naibbe poured A: n | 12 | 12 | yes |
| Naibbe poured A: unit | 5.559 | 5.559 | yes |
| Naibbe poured A: count | 3.428 | 3.428 | yes |
| Naibbe poured A: shift | 2.131 | 2.131 | yes |
| Naibbe poured A: word | 5.164 | 5.164 | yes |
| Naibbe poured A: m | 0.6167 | 0.6167 | yes |
| Naibbe poured A: sym | 5.658 | 5.658 | yes |
| Naibbe poured B: n | 12 | 12 | yes |
| Naibbe poured B: unit | 8.064 | 8.064 | yes |
| Naibbe poured B: count | 7.064 | 7.064 | yes |
| Naibbe poured B: shift | 0.9993 | 0.9993 | yes |
| Naibbe poured B: word | 6.423 | 6.423 | yes |
| Naibbe poured B: m | 0.8761 | 0.8761 | yes |
| Naibbe poured B: sym | 6.624 | 6.624 | yes |
| planted n=2 A: n | 24 | 24 | yes |
| planted n=2 A: unit | 61.4 | 61.4 | yes |
| planted n=2 A: count | 60.88 | 60.88 | yes |
| planted n=2 A: shift | 0.5177 | 0.5177 | yes |
| planted n=2 A: word | 46.45 | 46.45 | yes |
| planted n=2 A: m | 0.9916 | 0.9916 | yes |
| planted n=2 A: sym | 46.18 | 46.18 | yes |
| planted n=2 B: n | 24 | 24 | yes |
| planted n=2 B: unit | 66.19 | 66.19 | yes |
| planted n=2 B: count | 66.09 | 66.09 | yes |
| planted n=2 B: shift | 0.09731 | 0.09731 | yes |
| planted n=2 B: word | 50.04 | 50.04 | yes |
| planted n=2 B: m | 0.9985 | 0.9985 | yes |
| planted n=2 B: sym | 49.67 | 49.67 | yes |
| planted n=3 A: n | 24 | 24 | yes |
| planted n=3 A: unit | 57.15 | 57.15 | yes |
| planted n=3 A: count | 56.19 | 56.19 | yes |
| planted n=3 A: shift | 0.9623 | 0.9623 | yes |
| planted n=3 A: word | 43.25 | 43.25 | yes |
| planted n=3 A: m | 0.9832 | 0.9832 | yes |
| planted n=3 A: sym | 43.11 | 43.11 | yes |
| planted n=3 B: n | 24 | 24 | yes |
| planted n=3 B: unit | 64.7 | 64.7 | yes |
| planted n=3 B: count | 64.38 | 64.38 | yes |
| planted n=3 B: shift | 0.325 | 0.325 | yes |
| planted n=3 B: word | 48.92 | 48.92 | yes |
| planted n=3 B: m | 0.995 | 0.995 | yes |
| planted n=3 B: sym | 48.61 | 48.61 | yes |
| planted n=6 A: n | 24 | 24 | yes |
| planted n=6 A: unit | 45.4 | 45.4 | yes |
| planted n=6 A: count | 42.12 | 42.12 | yes |
| planted n=6 A: shift | 3.281 | 3.281 | yes |
| planted n=6 A: word | 34.46 | 34.46 | yes |
| planted n=6 A: m | 0.9277 | 0.9277 | yes |
| planted n=6 A: sym | 35 | 35 | yes |
| planted n=6 B: n | 24 | 24 | yes |
| planted n=6 B: unit | 59.66 | 59.66 | yes |
| planted n=6 B: count | 58.34 | 58.34 | yes |
| planted n=6 B: shift | 1.313 | 1.313 | yes |
| planted n=6 B: word | 45.15 | 45.15 | yes |
| planted n=6 B: m | 0.978 | 0.978 | yes |
| planted n=6 B: sym | 45.09 | 45.09 | yes |
| planted n=13 A: n | 24 | 24 | yes |
| planted n=13 A: unit | 17.37 | 17.37 | yes |
| planted n=13 A: count | 15.41 | 15.41 | yes |
| planted n=13 A: shift | 1.958 | 1.958 | yes |
| planted n=13 A: word | 13.14 | 13.14 | yes |
| planted n=13 A: m | 0.8872 | 0.8872 | yes |
| planted n=13 A: sym | 13.52 | 13.52 | yes |
| planted n=13 B: n | 24 | 24 | yes |
| planted n=13 B: unit | 37.73 | 37.73 | yes |
| planted n=13 B: count | 36.43 | 36.43 | yes |
| planted n=13 B: shift | 1.304 | 1.304 | yes |
| planted n=13 B: word | 28.53 | 28.53 | yes |
| planted n=13 B: m | 0.9655 | 0.9655 | yes |
| planted n=13 B: sym | 28.63 | 28.63 | yes |
| planted error, lowest cell | 15.56 | 15.56 | yes |
| planted error, highest cell | 66.3 | 66.3 | yes |
| disagreement Naibbe: npairs | 45 | 45 | yes |
| disagreement Naibbe: d_mean | 0.0188 | 0.0188 | yes |
| disagreement Naibbe: d_min | 0.004455 | 0.004455 | yes |
| disagreement Naibbe: d_max | 0.0337 | 0.0337 | yes |
| disagreement Naibbe: tok | 0.01465 | 0.01465 | yes |
| disagreement Naibbe: tok_count | 0.003406 | 0.003406 | yes |
| disagreement Naibbe: tok_shift | 0.01124 | 0.01124 | yes |
| disagreement Naibbe: floor d/2 | 0.009399 | 0.009399 | yes |
| disagreement Timm: npairs | 45 | 45 | yes |
| disagreement Timm: d_mean | 0.1137 | 0.1137 | yes |
| disagreement Timm: d_min | 0.08269 | 0.08269 | yes |
| disagreement Timm: d_max | 0.1491 | 0.1491 | yes |
| disagreement Timm: tok | 0.08529 | 0.08529 | yes |
| disagreement Timm: tok_count | 0.03 | 0.03 | yes |
| disagreement Timm: tok_shift | 0.05529 | 0.05529 | yes |
| disagreement Timm: floor d/2 | 0.05685 | 0.05685 | yes |
| disagreement Voynich A: npairs | 45 | 45 | yes |
| disagreement Voynich A: d_mean | 0.1262 | 0.1262 | yes |
| disagreement Voynich A: d_min | 0.08149 | 0.08149 | yes |
| disagreement Voynich A: d_max | 0.1935 | 0.1935 | yes |
| disagreement Voynich A: tok | 0.0972 | 0.0972 | yes |
| disagreement Voynich A: tok_count | 0.01954 | 0.01954 | yes |
| disagreement Voynich A: tok_shift | 0.07766 | 0.07766 | yes |
| disagreement Voynich A: floor d/2 | 0.06308 | 0.06308 | yes |
| disagreement Voynich B: npairs | 45 | 45 | yes |
| disagreement Voynich B: d_mean | 0.1277 | 0.1277 | yes |
| disagreement Voynich B: d_min | 0.08606 | 0.08606 | yes |
| disagreement Voynich B: d_max | 0.1615 | 0.1615 | yes |
| disagreement Voynich B: tok | 0.08693 | 0.08693 | yes |
| disagreement Voynich B: tok_count | 0.0116 | 0.0116 | yes |
| disagreement Voynich B: tok_shift | 0.07533 | 0.07533 | yes |
| disagreement Voynich B: floor d/2 | 0.06383 | 0.06383 | yes |
| ratio, count error / disagreement | 3.608 | 3.608 | yes |
| ratio, unit error / disagreement | 4.329 | 4.329 | yes |
| mix count share m, layout A | 0.6167 | 0.6167 | yes |
| mix count share m, layout B | 0.8761 | 0.8761 | yes |

### Tolerance (from replayed rows only)

| Error kind | Restart | T494 k* | Replay k* | T494 first fail | Replay first fail |
|---|---|---:|---:|---:|---:|
| mix | line | 20 | 20 | >20 | >20 |
| mix | paragraph | 10 | 10 | 20 | 20 |
| mix | page | 2 | 2 | 5 | 5 |
| count | paragraph | 5 | 5 | 10 | 10 |
| count | page | 2 | 2 | 5 | 5 |

### Planted cycles found, of 20 (T494 / replay; `d0` = only draw 0 replayed)

| Error kind | Restart | Layout | n | k=0 | k=2 | k=5 | k=10 | k=20 |
|---|---|---|---:|---|---|---|---|---|
| count | line | A | 2 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| count | line | A | 3 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| count | line | A | 6 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| count | line | A | 13 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| count | line | B | 2 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| count | line | B | 3 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| count | line | B | 6 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| count | line | B | 13 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| count | paragraph | A | 2 | 20 / 20 | 20 / 20 | 20 / 20 | 16 / 16 | 3 / d0 |
| count | paragraph | A | 3 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 14 / d0 |
| count | paragraph | A | 6 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / d0 |
| count | paragraph | A | 13 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / d0 |
| count | paragraph | B | 2 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 7 / d0 |
| count | paragraph | B | 3 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 18 / d0 |
| count | paragraph | B | 6 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / d0 |
| count | paragraph | B | 13 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / d0 |
| count | page | A | 2 | 20 / 20 | 20 / 20 | 14 / 14 | 6 / d0 | 0 / d0 |
| count | page | A | 3 | 20 / 20 | 20 / 20 | 20 / 20 | 16 / d0 | 3 / d0 |
| count | page | A | 6 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / d0 | 15 / d0 |
| count | page | A | 13 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / d0 | 20 / d0 |
| count | page | B | 2 | 20 / 20 | 19 / 19 | 8 / 8 | 3 / d0 | 1 / d0 |
| count | page | B | 3 | 20 / 20 | 20 / 20 | 14 / 14 | 4 / d0 | 0 / d0 |
| count | page | B | 6 | 20 / 20 | 20 / 20 | 20 / 20 | 18 / d0 | 5 / d0 |
| count | page | B | 13 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / d0 | 19 / d0 |
| shift | line | A | 2 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | line | A | 3 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | line | A | 6 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | line | A | 13 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | line | B | 2 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | line | B | 3 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | line | B | 6 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | line | B | 13 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | paragraph | A | 2 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | paragraph | A | 3 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | paragraph | A | 6 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | paragraph | A | 13 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | paragraph | B | 2 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | paragraph | B | 3 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | paragraph | B | 6 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | paragraph | B | 13 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | page | A | 2 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | page | A | 3 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | page | A | 6 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | page | A | 13 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | page | B | 2 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | page | B | 3 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | page | B | 6 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| shift | page | B | 13 | 20 / 20 | 20 / d0 | 20 / d0 | 20 / d0 | 20 / d0 |
| mix | line | A | 2 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | line | A | 3 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | line | A | 6 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | line | A | 13 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | line | B | 2 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | line | B | 3 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | line | B | 6 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | line | B | 13 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | paragraph | A | 2 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 14 / 14 |
| mix | paragraph | A | 3 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | paragraph | A | 6 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | paragraph | A | 13 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | paragraph | B | 2 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 15 / 15 |
| mix | paragraph | B | 3 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | paragraph | B | 6 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | paragraph | B | 13 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | page | A | 2 | 20 / 20 | 20 / 20 | 20 / 20 | 14 / 14 | 3 / 3 |
| mix | page | A | 3 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 8 / 8 |
| mix | page | A | 6 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | page | A | 13 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 |
| mix | page | B | 2 | 20 / 20 | 18 / 18 | 7 / 7 | 3 / 3 | 0 / 0 |
| mix | page | B | 3 | 20 / 20 | 20 / 20 | 17 / 17 | 7 / 7 | 0 / 0 |
| mix | page | B | 6 | 20 / 20 | 20 / 20 | 20 / 20 | 19 / 19 | 5 / 5 |
| mix | page | B | 13 | 20 / 20 | 20 / 20 | 20 / 20 | 20 / 20 | 19 / 19 |

### Pooled detection (160 draws; fully replayed rows only)

| Error kind | Restart | k | T494 | Replay |
|---|---|---:|---:|---:|
| count | paragraph | 2 | 1.0000 | 1.0000 |
| count | paragraph | 5 | 1.0000 | 1.0000 |
| count | paragraph | 10 | 0.9750 | 0.9750 |
| count | page | 2 | 0.9938 | 0.9938 |
| count | page | 5 | 0.8500 | 0.8500 |
| mix | line | 2 | 1.0000 | 1.0000 |
| mix | line | 5 | 1.0000 | 1.0000 |
| mix | line | 10 | 1.0000 | 1.0000 |
| mix | line | 20 | 1.0000 | 1.0000 |
| mix | paragraph | 2 | 1.0000 | 1.0000 |
| mix | paragraph | 5 | 1.0000 | 1.0000 |
| mix | paragraph | 10 | 1.0000 | 1.0000 |
| mix | paragraph | 20 | 0.9313 | 0.9313 |
| mix | page | 2 | 0.9875 | 0.9875 |
| mix | page | 5 | 0.9000 | 0.9000 |
| mix | page | 10 | 0.7688 | 0.7688 |
| mix | page | 20 | 0.4688 | 0.4688 |

### Report on merged rows (secondary)

| File | Result |
|---|---|
| t494.md | byte-identical |
| t494_tolerance.svg | byte-identical |
| report.log | byte-identical |

### Files over 100 kB (not committed)

| File | sha256 equals the committed T494 copy |
|---|---|
| control.jsonl | yes |
| grid_mix.jsonl | yes |

Decisive mismatches: none.
