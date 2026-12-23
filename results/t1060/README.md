# T1060: replay of T486

**Supported.** Every number in F564 and in `results/t486/` that decides a gate or the verdict reproduces. 26 of 27
output files match. `t486.json` differs only in the drift statistic's last digits, which depend on Python's hash seed.

Full replay, no subset. Python 3.14.7, numpy 2.5.5, one worker, nice 10. No old script changed and no path patched.

## Files

| Files | Count | Result |
|---|---:|---|
| Walk texts `*.lines.jsonl` | 20 | byte-identical |
| `t486.log`, `low_j.log`, `low_j.md`, `low_j.json`, `grid.svg` | 5 | byte-identical |
| `t486.md` | 1 | identical above the hand-written `## Reading` section |
| `t486.json` | 1 | 13 of 1,820 values differ (below) |

Per file: `files.csv`.

## Numbers

| Source | Quantity | Logged | Replayed | Match |
|---|---|---|---|---|
| F564 | scan settings on A within 25% of edge excess | 0 of 108 | 0 of 108 | yes |
| F564 | lowest scan edge excess | +0.216 | +0.216 | yes |
| F564 | highest scan edge excess | +2.252 | +2.252 | yes |
| F564 | chosen setting | r2_j025_s02_jump | r2_j025_s02_jump | yes |
| F564 | fixed, A: median misses | 4 | 4 | yes |
| F564 | fixed, A: median edge excess | 0.218 | 0.218 | yes |
| F564 | fixed, B: median misses | 7 | 7 | yes |
| F564 | fixed, B: median edge excess | 0.153 | 0.153 | yes |
| F564 | exploratory settings within 25% on A | 47 of 108 | 47 of 108 | yes |
| F564 | exploratory chosen setting | r4_j015_s02_jump | r4_j015_s02_jump | yes |
| F564 | r4 j .15, A: median misses | 2 | 2 | yes |
| F564 | r4 j .15, A: median edge excess | 0.147 | 0.147 | yes |
| F564 | r4 j .15, B: median misses | 7 | 7 | yes |
| F564 | r4 j .15, B: median edge excess | 0.088 | 0.088 | yes |
| F564 | r4 traits missed on A | drift near | drift near | yes |
| F564 | Voynich B edge excess | +0.250 | +0.250 | yes |
| F564 | near-repeats, chosen A vs Voynich A | +127% vs +25% | +127% vs +25% | yes |
| F564 | fitted chart, A median misses | 3 | 3 | yes |
| F564 | T467 fitted chart reproduced byte for byte | A 1 of 1, B 5 of 5 | A 1 of 1, B 5 of 5 | yes |
| F564 | legal words, control and all runs | pass True | pass True | yes |
| Reading | Voynich A edge excess | +0.138 | +0.138 | yes |
| Reading | walk near-repeat range | +127% to +132% | +127% to +132% | yes |
| Reading | Voynich near-repeats A, B | +25%, +29% | +25%, +29% | yes |
| Reading | r4 singleton share A, B | 0.59, 0.51 | 0.59, 0.51 | yes |
| Reading | Voynich singleton share A, B | 0.69, 0.68 | 0.69, 0.68 | yes |
| Verdict | T486 verdict | refuted | refuted | yes |

## The one difference

All 13 values are `results/{A,B}/traits/*/drift` (Spearman rho and its permutation p) in `t486.json`. The first is at
`results/t486/t486.json` path `/results/A/traits/0/drift/0`: -0.04749 logged, -0.04742 replayed. The largest gap is
.005, one permutation in 201 (for example .577 against .572). Full list: `json_diffs.csv`.

Cause: `js()` at `scripts/t156_161.py:102` sums over `set(a) | set(b)`. The set order changes with Python's hash seed,
so the float sums differ in the last bits and near-tied page pairs change rank in `spearman()`.
`t1060_hashseed.py` shows it on the manuscript's own pages: rho for A is .267458, .267459 and .267456 under hash
seeds 0, 1 and 2, and seed 0 repeats exactly (`hashseed.log`). The old run did not fix the hash seed.

No gate is affected. The drift gate is rho >= .1 with p < .01, the walk's rho is near 0, and every miss list and
printed two- or three-decimal value matches. Other results that save this statistic at full precision will not be
byte-identical on replay unless `PYTHONHASHSEED` is fixed.

## Deviations from the plan

`plan.md` counts 54 low-j runs. The low-j scan has 108 settings, so the total was 236 runs, not 192. The scope did not
change. Wall time was 31 minutes.

## Commands

From the worktree root, with `S=/private/tmp/claude-501/t1060run`, `S/t467` a copy of `results/t467`, and
`PY="nice -n 10 uv run -q --no-project --with numpy python -I -B"`.
`ARGS="~/Source/voynich-research ~/Source/voynich-log/dl/bible S/work ~/Source/voynich-log/dl S/t486"`.

| Command | Exit |
|---|---:|
| `PY scripts/t1060_one_worker.py scripts/t486_walk_unfitted.py ARGS > S/t486/t486.log 2>&1` | 0 |
| `PY scripts/t1060_one_worker.py scripts/t486_low_j.py ARGS > S/t486/low_j.log 2>&1` | 0 |
| `PY scripts/t486_plot.py S/t486/t486.json S/t467/t467.json S/t486/grid.svg > replay_plot.log` | 0 |
| `PY scripts/t1060_compare.py results/t486 results/t1060/replay results/t1060` | 0 |
| `PY scripts/t1060_jsondiff.py results/t486/t486.json results/t1060/replay/t486.json results/t1060/json_diffs.csv` | 0 |

`scripts/t1060_hashseed.py` takes `REPO BIBLES WORK DL` and runs with `-P -s -B` (`-I` ignores `PYTHONHASHSEED`),
under `PYTHONHASHSEED` 0, 1, 2 and 0 (all exit 0).

The replayed outputs are in `replay/` (about 8 MB).
