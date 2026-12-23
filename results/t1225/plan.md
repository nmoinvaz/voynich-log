# T1225 plan: replay T763

[Issue 828](https://github.com/nmoinvaz/voynich-log/issues/828). Written before any run of T763's scripts.

## Inputs

- Scripts: `scripts/t763_{index,units,report}.py`, byte-identical on origin/main and on T763's commit 3a919d83.
- Inventory tree: a `git archive` of 5621a759, the snapshot T763's plan freezes, extracted outside the
  repository, with the three T763 scripts copied into its `scripts/`. T763's README asks for the frozen
  branch, and the report asserts 1,110 scripts and a last finding of F852.
- Reader modules (`t328_gap_junction`, `t621_forms`, `vx`, `t375_final_forms`, `t383_context`): unchanged
  between 5621a759 and origin/main.
- Data (current, last changed in voynich-research on 2026-12-16):
  - ZL3b-n.txt `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`
  - IT2a-n.txt `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5`
- No solver, no random draws, no drift rho or p.

## Wrapper

`scripts/t1225_run.py` sets `t763_index.OUT` so nothing is written over `results/t763`, then calls
`t763_report.main`. No script is edited.

## Commands

From the worktree root. `T` is the extracted tree, `S` a scratch folder,
`R=$HOME/Source/voynich-research`, `D=$HOME/Source/voynich-log/dl`.

```sh
P="nice -n 10 python3.14 -I -B scripts/t1225_run.py"
$P $T results/t1225/replay $R $D/bible scripts $D            # replay
$P $T $S/run2 $R $D/bible scripts $D                         # second run, same bytes expected
for f in gap edge rare trace result; do $P $T $S/fault-$f $R $D/bible scripts $D $f; done
$P . $S/current $R $D/bible scripts $D                       # beside: origin/main's inventory
```

The five faults are the ones T763's README names; each should stop before writing. The last run is
expected to stop at the frozen-inventory assertion. It is not decisive.

## Time

Parsing the tree's 1,113 scripts, the dominant static step, took 2.9 s on a loaded machine. The full
replay is expected under 3 minutes and all runs under 20 minutes, in one process. No subset.

## Decisive numbers

All cells of the six outputs (`positions.csv`, `counts.csv`, `finding_audit.csv`, `scripts.csv`,
`unresolved.csv`, `flagged.md`), the printed inventory counts, and every number in T763's README and F876.
