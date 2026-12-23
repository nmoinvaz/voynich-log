# T1210: replay of T720

**Supported.** Every number in results/t720 and in findings rows F826 and F827 reproduces exactly.

T720's seven scripts ran unchanged, with their own seeds, on the coordinator's Mac. Full replay, no subset. No patched copies,
no solver, no drift statistics. One process at nice 10. Research checkout 816e49d8. Their SHA-256 sums match `results/t720/ORDER.md`.

## Files that are not byte-identical

| File | What differs |
|---|---|
| fixture.log | the original ends with an extra line `rc=0`, added by its shell driver; the 11 script lines are equal |
| fixture_mutate_plant.log | same, extra `rc=1` |
| t720.svg | one footnote line naming the host: `AMD EPYC` originally, `Apple M5, 32 GB, macOS 27.0.1` here |
| logs/diag.done, g10.done, stage1.done | not produced: job markers from the original driver, not written by any script |

`plan.md` and `ORDER.md` are hand-written and were not regenerated. The other 45 compared files are byte-identical.
New here: logs for ctrl10, graph and the two report steps (the home path in graph.log is written as `~`).

## Numbers

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Item 6 pooled peak, z0 | .0529, 7.12 | .0529, 7.12 | yes |
| Item 6 base (6), halfway | +.0097, +.0313 | +.0097, +.0313 | yes |
| frac, added by exact expectation | .0065, +.0278 | .0065, +.0278 | yes |
| Planted pooled peak, error | +.0367, 17.3% (limit 10%) | +.0367, 17.3% | yes |
| Six planted peaks | .022 .051 .052 .006 .047 .041 | same | yes |
| Diagnostic base mean (SD), 15 bases | +.0061 (.0217) | +.0061 (.0217) | yes |
| Diagnostic planted mean (SD) | +.0357 (.0210) | +.0357 (.0210) | yes |
| Paired added peak (SD) | +.0296 (.0050) | +.0296 (.0050) | yes |
| Halfway, error | +.0295, 20.9% | +.0295, 20.9% | yes |
| SE of base mean, of paired mean | .0056, .0013 | .0056, .0013 | yes |
| Plant above calibration target | about 12%, 11.7% | 11.8%, 11.7% | yes |
| Design check: half plant present, hands 1-3 | 5-10 of 20 | 5-10 of 20 | yes |
| Design check table, 10 rows | plan.md | recomputed from results/t692/gate | yes, all cells |
| Item 10 A real, base, q, planted | .7768, .2633, .705, .5200 | same | yes |
| Item 10 B real, base, q, planted | .8099, .2385, .702, .5242 | same | yes |
| Item 10 gate, 12 cells | 20 of 20 each | 20 of 20 each | yes |
| ZL values, cells 1A, 2B, 3B | .778, .822, .803 | .7779, .8219, .8033 | yes |
| ZL cells 3A, 5B | .751, .776 | .7513, .7759 | yes |
| ZL bars, verdict cells | .23-.27 | .2325-.2662 | yes |
| Six Bibles, real and bar | .34-.45, .21-.28 | .337-.452, .213-.281 | yes |
| Item 10 verdict, ZL and IT2a | shared | shared | yes |
| Item 6 | control-failed | control-failed | yes |
| Real values equal T692's stored files | all equal | all equal | yes |
| Fixture, mutated plant | exit 0, exit 1 | exit 0, exit 1 | yes |

Every value in the gate and score tables is covered by the byte-identical gate.json, gate_table.md, score_tables.md,
verdict.json, real_*.json and gate10_*.jsonl. See [compare.md](compare.md).

## Wording notes (not decisive)

- F826 gives "noisy base mean (SE .006)". .0056 is the SE of the 15-base diagnostic mean. The check that failed used 6 bases,
  whose SE is about .009 (`results/t720/plan.md` says "near .008").
- `results/t720/plan.md`, design expectation: the half plant lifts a layout "by about +.26". The calibration gives +.257 (A)
  and +.286 (B).

No finding rounds a number differently from T720's own files.

## Commands

    nice -n 10 gtimeout 3600 bash scripts/t1210_run.sh            # exit 0
    uv run -q --no-project python -I -B scripts/t1210_compare.py  # exit 0

Per-step exit codes and seconds are in [exits.txt](exits.txt). All are 0 except `fixture_mutate`, which must exit 1.
The compare script was written while the replay ran, after plan.md and before the outputs were compared.
Its first run exited 1 (it looked for plan.md in the replay folder); the path was fixed.
