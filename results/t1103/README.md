supported

# T1103: replay of T759

Issue #706. Plan: `plan.md`, committed at af4af4cd before any replay run. Full replay, no subset.

Every number in `results/t759` and in F851 reproduces. All gate, score and report outputs are byte-identical.

## Files

| Files in results/t759 | Replay in results/t1103/replay |
|---|---|
| gate_ZL3b.json, gate_IT2a.json, gate_*.log | byte-identical |
| score_ZL3b.json, score_IT2a.json, score_*.log | byte-identical |
| t759.md, report.log, fixture.log | byte-identical |
| fixture_--mutate=*.log (4) | same error at the same line; only the script path differs |
| done.gate_*.txt, done.score_*.txt (4) | same exit 0; only the time differs |
| t759.svg | one line differs: the host specs in the footnote |

## Numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| ZL3b line pairs / pages | 3311 / 196 | 3311 / 196 | yes |
| IT2a line pairs / pages | 3277 / 196 | 3277 / 196 | yes |
| ZL3b gate detected, false of 20 | 20, 1 | 20, 1 | yes |
| IT2a gate detected, false of 20 | 20, 0 | 20, 0 | yes |
| ZL3b seven-pair O / E | 225 / 220.3 | 225 / 220.3 | yes |
| ZL3b O/E, interval, p | 1.02, 0.93-1.12, .354 | 1.02, 0.93-1.12, .354 | yes |
| IT2a seven-pair O / E | 222 / 208.1 | 222 / 208.1 | yes |
| IT2a O/E, interval, p | 1.07, 0.97-1.17, .118 | 1.07, 0.97-1.17, .118 | yes |
| Last glyphs O/E, ZL3b / IT2a | 1.07 / 1.06 | 1.07 / 1.06 | yes |
| Within one word O/E, ZL3b / IT2a | 1.17 / 1.17 | 1.17 / 1.17 | yes |
| Within one word p, ZL3b / IT2a | .005 / .007 | .005 / .007 | yes |
| The rest O/E, ZL3b / IT2a | 0.83 / 0.87 | 0.83 / 0.87 | yes |
| ZL3b same-class O / E | 670 / 742.2 | 670 / 742.2 | yes |
| Call, both readings | do not pair | do not pair | yes |

The remaining per-pair and per-class cells are covered by the byte-identical `t759.md` and score files.

## Commands

From the worktree root, one at a time at nice 10. Wall times are at a load average of 140 to 220.

| Command | Exit | Seconds |
|---|---|---|
| scripts/t1103_t759_run.sh fixture | 0 | 6 |
| scripts/t1103_t759_run.sh fixture --mutate=any | 1 (expected) | 11 |
| scripts/t1103_t759_run.sh fixture --mutate=cut | 1 (expected) | 6 |
| scripts/t1103_t759_run.sh fixture --mutate=lastglyph | 1 (expected) | 3 |
| scripts/t1103_t759_run.sh fixture --mutate=strict | 1 (expected) | 3 |
| scripts/t1103_t759_run.sh gate ZL3b | 0 | 206 |
| scripts/t1103_t759_run.sh gate IT2a | 0 | 252 |
| scripts/t1103_t759_run.sh score ZL3b | 0 | 720 |
| scripts/t1103_t759_run.sh score IT2a | 0 | 76 |
| scripts/t1103_t759_run.sh report | 0 | 1 |
| nice -n 10 uv run -q --no-project --with numpy python -B scripts/t1103_t759_graph.py | 0 | 0 |

Python 3.14.7, numpy 2.5.5. Seed 759. No solver.

## Patched copies

- `scripts/t1103_t759_run.sh`: script and output folders point at the worktree and `results/t1103/replay/`.
- `scripts/t1103_t759_graph.py`: output folder `results/t1103/replay/`.

The analysis scripts ran unchanged.

## Disagreements with the text

No number disagrees. One wording point: `results/t759/README.md` and the graph call the beside rows "post hoc",
but `results/t759/plan.md` listed them before any score. They are ungated, not post hoc.
