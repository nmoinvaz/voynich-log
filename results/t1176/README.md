# T1176: replay of T741

**Supported.** T741's unchanged scripts, rerun on the current data, give every decisive number in results/t741 and in
F834 again. The verdict is again mixed. `gate.md`, `tables.md`, `after.md` and `observed.json` are byte-identical.

One replayed file differs: `t741.svg`, in line 89 only. That is the footnote naming the machine (logged
"Apple M5 Pro, 48 GB, macOS 27.2.1", replayed "Apple M5, 32 GB, macOS 27.0.1").

## Files

| T741 file | Replayed | Result |
|---|---|---|
| gate.md | [replay/gate.md](replay/gate.md) | byte-identical |
| tables.md | [replay/tables.md](replay/tables.md) | byte-identical, and on a second run |
| after.md | [replay/after.md](replay/after.md) | byte-identical |
| observed.json | [replay/observed.json](replay/observed.json) | byte-identical, and on a second run |
| t741.svg | [replay/t741.svg](replay/t741.svg) | differs in the machine footnote only |

`plan.md` and `README.md` are hand-written and were not regenerated. Their numbers are in the table below.

## Numbers

| Number | Logged | Replayed | Match |
|---|---:|---:|---|
| ZL D point | -.017 | -0.017 | yes |
| ZL D lo | -.047 | -0.047 | yes |
| ZL D hi | .014 | 0.014 | yes |
| ZL Pooled point | .043 | 0.043 | yes |
| ZL Pooled lo | .028 | 0.028 | yes |
| ZL Pooled hi | .059 | 0.059 | yes |
| ZL recto excess | .035 | 0.035 | yes |
| ZL verso excess | .052 | 0.052 | yes |
| GC2a D point | -.006 | -0.006 | yes |
| GC2a D lo | -.043 | -0.043 | yes |
| GC2a D hi | .029 | 0.029 | yes |
| GC2a Pooled point | -.001 | -0.001 | yes |
| GC2a Pooled lo | -.018 | -0.018 | yes |
| GC2a Pooled hi | .018 | 0.018 | yes |
| GC2a recto excess | -.004 | -0.004 | yes |
| GC2a verso excess | .002 | 0.002 | yes |
| gate ZL All detected (of 20) | 20 | 20 | yes |
| gate GC All detected (of 20) | 19 | 19 | yes |
| gate ZL B detected (of 20) | 17 | 17 | yes |
| gate GC B detected (of 20) | 18 | 18 | yes |
| gate ZL A detected (of 20) | 11 | 11 | yes |
| gate GC A detected (of 20) | 9 | 9 | yes |
| ZL last gap alone point | .071 | 0.071 | yes |
| ZL last gap alone lo | .054 | 0.054 | yes |
| ZL last gap alone hi | .088 | 0.088 | yes |
| GC2a last gap alone point | .019 | 0.019 | yes |
| GC2a last gap alone lo | .005 | 0.005 | yes |
| GC2a last gap alone hi | .034 | 0.034 | yes |
| ZL without last gap, pooled point | -.003 | -0.003 | yes |
| ZL without last gap, pooled lo | -.022 | -0.022 | yes |
| ZL without last gap, pooled hi | .016 | 0.016 | yes |
| GC2a without last gap, pooled point | -.020 | -0.020 | yes |
| GC2a without last gap, pooled lo | -.038 | -0.038 | yes |
| GC2a without last gap, pooled hi | -.000 | -0.000 | yes |
| ZL top lines ratio | .95 | 0.95 | yes |
| ZL bottom lines ratio | 1.25 | 1.25 | yes |
| ZL bottom lines lo | .97 | 0.97 | yes |
| ZL bottom lines hi | 1.54 | 1.54 | yes |
| ZL bottom lines p | .044 | 0.044 | yes |
| ZL other final lines ratio | 1.05 | 1.05 | yes |
| GC2a top lines ratio | .99 | 0.99 | yes |
| GC2a bottom lines ratio | 1.33 | 1.33 | yes |
| GC2a bottom lines lo | 1.04 | 1.04 | yes |
| GC2a bottom lines hi | 1.66 | 1.66 | yes |
| GC2a bottom lines p | .022 | 0.022 | yes |
| GC2a other final lines ratio | 1.10 | 1.10 | yes |
| ZL r pages | 88 | 88 | yes |
| ZL v pages | 86 | 86 | yes |
| GC r pages | 88 | 88 | yes |
| GC v pages | 86 | 86 | yes |
| single-leaf pages | 174 | 174 | yes |
| ZL paragraph lines on kept pages (with a position or not) | 3643 | 3643 | yes |
| excluded pages | 33 | 33 | yes |
| excluded paragraph lines | 487 | 487 | yes |
| excluded pages in plan's list and in the file | 33 | 33 | yes |
| ZL comma total (T680) | 2460 | 2460 | yes |
| GC2a comma total (T680) | 2242 | 2242 | yes |
| ZL page-bottom lines not paragraph-final | 0 | 0 | yes |
| GC page-bottom lines not paragraph-final | 0 | 0 | yes |

59 compared, 59 equal, 0 within rounding, 0 differ.

The eight planted faults each stopped with exit 1, as logged. F834's "rerun here: score tables identical" holds.

## Commands

`scripts/t1176_run.sh TREE` ran on the coordinator Mac, one process at nice 10, numpy only, in under 4 minutes.
`TREE` is a folder outside the repo holding byte-for-byte copies of the scripts, so no script was patched and
results/t741 was never written. The data came from ~/Source/voynich-research (816e49d8) and ~/Source/voynich-log/dl.
The comparison is `scripts/t1176_compare.py TREE`.

```
fixture exit 0 0s
mutate=exclude exit 1 1s
mutate=drop exit 1 0s
mutate=position exit 1 1s
mutate=sign exit 1 0s
mutate=exchange exit 1 0s
mutate=page exit 1 1s
mutate=move exit 1 0s
mutate=verdict exit 1 1s
gate exit 0 3s
score exit 0 16s
score2 exit 0 17s
two score runs identical exit 0
after exit 0 122s
graph exit 1 0s
graph (rerun without -I) exit 0 0s
```

## Notes

- `t741_graph.py` failed once with exit 1 under `python -I`, which hides `data_graphs.py` beside it. It was rerun
  without `-I`, unchanged, and `t1176_run.sh` now does that.
- F834's gate commit dbd347cf is on `origin/runs/i344-t741`, not in main's history. Its `gate.md` matches the replay.
  The results commit's `t741_edges.py` differs from it only by also keeping each line's key.
