# T1176 plan: replay T741

Written before any replay output. So far only the fixtures and a timing of the loader, five exchanged pages and one
interval call were run. None printed a value.

## Commands

`scripts/t1176_run.sh TREE` copies the committed scripts, byte for byte, into a tree outside the repo, links the
other result folders they read, and runs them there. They write `results/t741/observed.json` and `t741.svg` relative
to their own location, so T741's files are never touched. No script is patched.

```
t741_edges.py REPO BIBLES SCRIPTS DL fixture
t741_edges.py REPO BIBLES SCRIPTS DL fixture --mutate=exclude|drop|position|sign|exchange|page|move|verdict
t741_edges.py REPO BIBLES SCRIPTS DL gate
t741_edges.py REPO BIBLES SCRIPTS DL score     (twice)
t741_after.py REPO BIBLES SCRIPTS DL
t741_graph.py
```

REPO is ~/Source/voynich-research (816e49d8), DL is ~/Source/voynich-log/dl, BIBLES is DL/bible, SCRIPTS is the
tree's scripts folder. Seeds are the scripts' own (741). numpy only, one process, nice 10, OMP_NUM_THREADS=1.
No solver and no drift values. Worktree base 24c9cf01, solver 73d38a1c (not used).

## Run time

Loading takes 1.1 s, exchanging five pages 0.13 s, one interval call 0.05 s. The whole run should take under 10
minutes, so everything is replayed and there is no subset. Time cap: 1 hour.

## Rule

The issue's: supported if every decisive number reproduces exactly (all numbers in results/t741 and F834 are
decisive), refuted if one differs, undecided if a script cannot run.
