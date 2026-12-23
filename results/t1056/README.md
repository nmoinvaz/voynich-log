supported

T495 (F584) reproduces. controls.md, results.md and run.log are byte-identical to results/t495/.
The full replay ran, with no subset. The script is unchanged: no wrapper, patched copy or
multiprocessing pool.

## Command and exit codes

From the worktree root (origin/main 206ba6f8), one process at nice -n 10, 30 minute cap, 2 s run time.
Python 3.14.7, standard library only.

| Command | Exit |
|---|---:|
| `gtimeout 1800 nice -n 10 uv run -q --no-project python -I -B scripts/t495_decan_arcs.py . . . ~/Source/voynich-log/dl results/t1056/replay > results/t1056/replay/run.log` | 0 |
| `cmp results/t495/controls.md results/t1056/replay/controls.md` | 0 |
| `cmp results/t495/results.md results/t1056/replay/results.md` | 0 |
| `cmp results/t495/run.log results/t1056/replay/run.log` | 0 |

Input hashes are in plan.md.

## Files

| File | sha256 (logged and replayed) | Match |
|---|---|---|
| controls.md | c250824521b5ba79598c385a30944e9187bfb4cc3f34a7df1779a29b4b6b6ae9 | yes |
| results.md | 39aaf6a5ab149494583dc00b3b7ae9c96b004886f3267abc0ec02e7c6daea3b5 | yes |
| run.log | 04667bd00f8fbf40c7e31e4386b0d8d1f94c1d6af12616a900e6ce19478ce796 | yes |

Every number in results/t495/ outputs is therefore matched. results/t495/plan.md was written by hand
and is not an output.

## F584 and the T495 task row

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Testable rings | 4 | 4 | yes |
| Layout clusters | 3 | 3 | yes |
| Clusters hit, ZL3b | 1 of 3 | 1 of 3 | yes |
| Cluster p, ZL3b | .457 | .4568 | yes |
| Clusters hit, IT2a grouping | 1 of 3 | 1 of 3 | yes |
| Cluster p, IT2a grouping | .457 | .4568 | yes |
| Rings hit | 2/4 | 2/4 | yes |
| Per-ring p | .217 | .2174 | yes |
| Rings starting at 120 or 240 | 0 | 0 of 4 | yes |
| Zodiac pages | 12 | 12 | yes |
| Ring starts | 28 | 28 | yes |
| Start clock range | 08:45 to 11:30 | 08:45 to 11:30 | yes |
| Start arc, degrees | 82.5 | 82.5 | yes |
| Synthetic files per row | 200 | 200 | yes |
| Planted found | 1.000 (100%) | 1.000 | yes |
| Half planted found | 73.5% | 0.735 | yes |
| Unplanted false alarms | .025 (2.5%) | 0.025 | yes |
| Untestable 10+5 pages | 4 | 4 (f70v1, f71r, f71v, f72r1) | yes |
| Verdict of T495 | refuted | refuted | yes |

## Notes

No logged number disagrees. Two limits of the old text, neither changing the verdict:

- The 36 degree sensitivity fails its own control (planted found 0.000, controls.md). results.md still
  prints its manuscript row. The script gates only on the 12 degree control. That row carries no weight,
  and F584 does not cite it.
- The IT2a score uses IT2a grouping with ZL3b clocks, so it does not independently check the start
  positions. F584 says "ZL3b and IT2a grouping".
