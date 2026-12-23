# T1495: independent recount of T717

**Verdict: supported.** Under T717's own conventions every deciding value matches, and the gate
outcomes and the call follow. No failing case.

| Check | Result |
| --- | --- |
| Deciding values (F805 and the hypothesis) | 35 of 35 pass |
| All values in `checks.csv` | 45 of 45 pass |
| T717's score, gate, calibration and inventory tables (`tables.csv`) | 543 of 543 identical |
| T667's line inventories, ZL3b, IT2a and GC2a | identical |

| ZL3b cell | Lines | Mean D | 95% interval | Gate (of 20) | Null SD |
| --- | --- | --- | --- | --- | --- |
| Hand 1 (A) | 132 | +.474 | +.298 to +.653 | 16, pass | .0939 |
| Hand 2 (B) | 139 | +.207 | +.023 to +.378 | 8, fail | .0861 |
| Hand 3 (B) | 257 | +.310 | +.191 to +.416 | 12, fail | .0655 |
| Hand 5 (B) | 11 | -.354 | -.837 to +.289 | 2, fail | .2953 |

IT2a passes hand 1 only (17, 8, 13 of 20). GC2a passes none (11, 8, 9). The call is untestable in
all three readings. Calibration: 3,000 draws, mean +.027850, variance .998245. Commit 49029149
holds the plan and gate and no scores.

## Blind first counts

The counts pushed before any code was read are in `first/`. Under the plan's own parse choices only
13 of 35 deciding values matched. Line inventories differed, mostly from the split rule. The call was
still untestable (ZL3b hands 1, 2 and 3: 15, 3 and 9 of 20).

## Unstated steps

Each row puts one step back to the plan's choice and keeps the rest of T717's convention. The full
effects are in `unstated.csv`.

| Step | T717's convention | Values changed | Deciding failures |
| --- | --- | --- | --- |
| readable | a word is readable only if it is all a-z | 22 | 9 |
| split | guessed split: the next first word is unattested inside lines, or the joined form is commoner | 35 | 22 |
| drop | that guessed first word is removed from its own line | 33 | 20 |
| unknown | only an unreadable next first word drops a line | 34 | 19 |
| paragraph | `<%>` or an `@` locus also opens a paragraph | 9 | 3 |
| gcmap | GC2a is mapped to EVA with T442's table | 4 | 1 |
| secsd | section groups use the hand cell's word SD | 1 | 1 |
| stream | bootstrap draws from numpy `default_rng(663)` | 9 | 0 |
| calseed | calibration shuffles use `Random(717)` | 2 | 0 |
| ownlang | each reading takes `$L` from its own headers | 0 | 0 |

The split, drop, unknown and paragraph rules are described in `results/t663/plan.md`. That report was
not among those read before the first counts. T717's plan points to them only as T667's and T663's.

The call stays untestable under every row above. The gate outcomes are less firm. Hand 1 passes at
exactly 16 of 20, and the readable, split, drop or unknown rows each drop it to 14 or 15. "Every
section group fails" also depends on the split, unknown and GC mapping rules.

## Text slip

- `results/t717/notes.md:6` and `findings.csv:806` (F805) give the null SD of a B cell or B hand as
  .066 to .086. That covers hands 2 and 3. Hand 5 is also a B hand, at .295
  (`results/t717/scores.md:12`). The verdict is unaffected.

## Not checked

F805 says "rerun here: score log identical". T717's scripts were not run. `scores.md` and
`score.log` are identical files.

## Exposure and deviations

- The runner had read `zl_lines`, `vx.py` and `mx.py` before this task. T717's imports reach `vx.py`
  and `mx.py`, not `zl_lines`.
- No t717, t693 or t667 script was opened before the first counts were pushed. The runner recalls no
  T717 code from an earlier task.
- The issue names surface-laptop-4 and Python 3.10. This ran on the Mac mini with Python 3.14.
- `scripts/t1495_pcg.py` reimplements numpy's bootstrap draws in the standard library.

## Commands

From the repository root, Python 3.14 `-I -B`, one process at nice 10:

```
bash scripts/t1495_run.sh results/t1495 results/t1495 > results/t1495/run.log 2>&1
bash scripts/t1495_run.sh <scratch>/run2 <scratch>/out2 > <scratch>/run2.log 2>&1
```

All 13 steps of each run exit 0 (`run.log`). The tables, CSVs and logs of the two runs are byte-identical
by `cmp`. `-I` ignores `PYTHONHASHSEED`, so the runs used different hash seeds. The revert runs write
`revert_*` folders, which are not committed.

The extended count script still reproduces the pushed `first/` counts byte for byte.
