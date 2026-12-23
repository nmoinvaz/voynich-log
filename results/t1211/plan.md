# T1211: replay plan for T723

Hypothesis, rule and acceptance are in issue 814. This file fixes the commands
before any replay run.

## Scope

Full replay, no subset. The fixture mode takes 0.6 s and the whole run is
expected to take under 2 minutes of one process.

The five deliberate faults listed in the old README are replayed too.

## Commands

From the worktree root, at nice -n 10, with
`py` = `nice -n 10 uv run -q --no-project --with numpy python -I -B` and
`clean` = `py scripts/t723_clean.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.

```
clean fixture                        > results/t1211/replay/fixture.txt
clean gate                           > results/t1211/replay/gate.md
clean score                          > results/t1211/replay/tables.md
py scripts/t1211_t723_graph.py       > results/t1211/replay/graph.txt
clean fixture --mutate=comma|page|sign|tie
clean score --mutate=gate
```

The score mode reads results/t723/gate.md (the old frozen gate) and stops if the
rebuilt gate differs from it by a byte.

scripts/t1211_t723_graph.py is a sed copy of scripts/t723_graph.py whose only
change is the folder it reads tables.md from and writes t723.svg to
(results/t1211/replay).

## Environment

Python 3.14.7 and NumPy 2.5.5 through uv. The old run used another virtual
environment's interpreter. No solver is called, no script imports t156_161.py,
and T723 uses no worker pool.

## Comparison

gate.md, tables.md and t723.svg byte for byte against results/t723/. Every
number in results/t723/README.md and in findings row F812 against the replayed
files.
