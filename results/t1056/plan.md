# T1056 plan: replay of T495

Written before any replay run. The only run so far is a timing of 20 synthetic files on a made-up
layout, which reads no manuscript file and prints only its elapsed time.

## Command

From the worktree root (origin/main 206ba6f8). The script takes `REPO BIBLES WORK DL OUT_DIR`; the
first three are unused. Its seed (495), file count (200) and tolerances are fixed in the script, so
no other argument is needed.

```sh
nice -n 10 uv run -q --no-project python -I -B scripts/t495_decan_arcs.py \
  . . . ~/Source/voynich-log/dl results/t1056/replay > results/t1056/replay/run.log
```

No `--with` package: the script and its one import (`t459_hands`, `page_info`) use only the standard
library. No multiprocessing pool, so no wrapper or patched copy.

## Inputs

| File | sha256 |
|---|---|
| dl/ivtff/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| dl/ivtff/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

## Run time and scope

20 synthetic files took 0.05 s. The script scores 1800 (200 x 3 modes x 3 tolerances), so the
expected run time is under 1 minute. Full replay, no subset. Time cap 30 minutes.

## Comparison

`cmp` of controls.md, results.md and run.log against results/t495/, then every number in the F584
row and the T495 task row against the replayed files. Supported if all decisive numbers reproduce
exactly. results/t495/plan.md is a pre-registration text, not an output, and is not regenerated.
