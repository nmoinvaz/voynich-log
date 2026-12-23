Supported. T622 (F695) reproduces exactly in a full replay of its committed script.

# T1092: replay of T622

`scripts/t622_pages.py` ran unchanged, with its own seeds (62200-62219 for controls, 622 for the
manuscript). No wrapper or patch was needed. The solver is not used. Plan: [plan.md](plan.md).

## Compared numbers

Logged values are from `results/t622/t622.md` and F695 in `findings.csv`.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| controls.tsv (160 rows: inserted, eligible, top, excess, p, flag) | committed file | byte-identical | yes |
| 3% concentrated detections, ZL / IT2a | 20 / 20 | 20 / 20 | yes |
| 3% even detections, ZL / IT2a | 0 / 0 | 0 / 0 | yes |
| 1% concentrated detections, ZL / IT2a | 17 / 16 | 17 / 16 | yes |
| 1% even detections, ZL / IT2a | 0 / 1 | 0 / 1 | yes |
| ZL one-offs: eligible, selected | 1,261, 63 | 1261, 63 | yes |
| ZL one-offs: excess per 1,000, p | +26.919, .006 | +26.919126, .006 | yes |
| ZL words seen 2-4 times: eligible, selected | 1,222, 61 | 1222, 61 | yes |
| ZL words seen 2-4 times: excess, p | +8.711, .151 | +8.711237, .151 | yes |
| IT2a one-offs: eligible, selected | 1,290, 64 | 1290, 64 | yes |
| IT2a one-offs: excess per 1,000, p | +24.501, .006 | +24.501073, .006 | yes |
| IT2a words seen 2-4 times: eligible, selected | 1,231, 62 | 1231, 62 | yes |
| IT2a words seen 2-4 times: excess, p | +6.283, .192 | +6.283239, .192 | yes |
| One-off totals against T385cx, ZL / IT2a | 1261 / 1290 | 1261 / 1290 | yes |
| Second run, controls table | byte-identical | byte-identical | yes |
| 3% arm labels swapped | stops before manuscript scoring | stopped, exit 1 | yes |

## Commands

From the worktree, with `REPO=~/Source/voynich-research`, `DL=~/Source/voynich-log/dl` and
`PY="nice -n 10 uv run -q --no-project --with numpy python -I -B"`.

| Command | Exit | Seconds |
|---|---:|---:|
| `$PY scripts/t622_pages.py "$REPO" "$DL/bible" scripts "$DL" > results/t1092/replay/controls.tsv 2> results/t1092/replay/scores.txt` | 0 | 15 |
| same, to `controls_2.tsv` and `scores_2.txt` | 0 | 17 |
| same with `--mutate=swap-arms`, to `controls_mutate.tsv` and `mutate.txt` | 1 (expected) | 18 |

## Scope

No number disagrees. The replay reruns the same code on the same data, so it checks
reproducibility and not the method. The statement in `t622.md` that the two readings cover the same
pages is not printed by the script and was not checked separately.
