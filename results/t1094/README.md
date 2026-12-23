# T1094: replay of T660

**supported.** Every number in results/t660 returns on rerun. Six of the seven files are byte-identical; `t660.svg` differs only in the footnote's host name. F739 has two wording errors against T660's own table, listed below. Neither is a decisive number and neither changes a call.

## Commands

Plan: `plan.md`, committed before the run (e712314f). Base origin/main 99be9b73, research checkout 816e49d8, Python 3.14.7, numpy 2.5.5. No solver, no pool, no path patch, no subset. Run time 48 s.

```
perl -e 'alarm 3600; exec @ARGV' sh scripts/t1094_run.sh results/t1094/replay
```

| Step | Exit |
|---|---:|
| `t660_gallows.py ... repro` | 0 |
| `t660_gallows.py ... gc` | 0 |
| `t660_gallows.py ... report` | 0 |
| `t660_graph.py` | 0 |
| `repro --mutate=flag` (deliberate error, must fail) | 1 |
| `repro --mutate=fixture` (deliberate error, must fail) | 1 |

In the committed mutate logs the home directory is rewritten to `~`.

## Files

| results/t660 | Replay |
|---|---|
| t660.md | identical |
| repro.json | identical |
| gc.json | identical |
| adapter_controls.md | identical |
| repro.log | identical |
| gc.log | identical |
| report.log | identical |
| t660.svg | one line differs: host footnote |
| plan.md | not an output |

## F739 numbers

| Quantity | Logged | Replayed | Match |
|---|---|---|---|
| A within O/E, GC2a / ZL3b / IT2a | .539 / .559 / .599 | .539 / .559 / .599 | yes |
| A within p, GC2a | .002 | .00200 | yes |
| B within O/E, GC2a / ZL3b / IT2a | 1.089 / 1.047 / 1.010 | 1.089 / 1.047 / 1.010 | yes |
| B within p range | .59-.86 | .593-.859 | yes |
| A within O, all three readings | 10 | ZL3b 10, IT2a 11, GC2a 10 | **no (IT2a)** |
| A within E range | 17.9-18.6 | 17.883-18.562 | yes |
| Page pool A O/E range | .497-.547 | .497-.547 | yes |
| Page pool A p range | .0005-.0045 | .0005-.0045 | yes |
| B across O/E range | .994-1.071 | .994-1.071 | yes |
| Planted shortage found, A and B within | 19-20/20 | 19-20/20 | yes |
| False detections in those cells | 0/20 | 0/20 | yes |
| A across withheld in all three readings | yes | yes | yes |
| A across plants found | 0-2/20 | type pool 0, 3, 0; page pool 2, 9, 3 (ZL3b, IT2a, GC2a) | **no** |
| A across E range | 4-6 | 4.111-6.217 | yes |
| ZL3b and IT2a return T636's rows, direct and through adapter | yes | yes | yes |
| GC adapter matches T637 | yes | yes (.918 of 19,719; .914 of 18,299) | yes |

## Disagreements with the text

1. F739 says A within has 10 observed in all three readings. IT2a has 11 (`results/t660/t660.md` line 10; its O/E .599 is 11/18.360).
2. F739 says A-across plants were found 0-2/20. The T660 control table has 0 to 9 of 20 (`results/t660/t660.md`, control rows for IT2a A across: 3 type, 9 page; GC2a A page across: 3). All are far below the 18 needed, so the cells stay withheld.

Not replayed: "T647 found no earlier report of this", a literature statement.
