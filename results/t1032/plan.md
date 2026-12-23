# T1032 plan: replay of T376

Written before any replay run. Only a timing probe ran: module import, one line load and one `swaps(L, "cfh")` call, with nothing printed but the times.

## Commands

All with `nice -n 10 uv run -q --no-project --with numpy python -I -B`, one process.
`W` = ~/Source/voynich-log-wt/replay/t1032, `R` = ~/Source/voynich-research, `D` = ~/Source/voynich-log/dl.

Committed script, unchanged (seed 376 is inside it), once per transcription (cwd W):

    scripts/t376_display_forms.py R D/bible /private/tmp/claude-501/t1032 D voynich_20261028/data/ZL3b-n.txt results/t1032/replay/t376_ZL3b-n.md
    scripts/t376_display_forms.py R D/bible /private/tmp/claude-501/t1032 D voynich_20261028/data/IT2a-n.txt results/t1032/replay/t376_IT2a-n.md

F390's body-line figures, placebo count and planted-class result are not printed by the committed script.
They came from uncommitted review scripts that still sit in a session scratch folder.
Copies are committed here with path changes only (cwd R, so relative data paths resolve):

    W/scripts/t1032_x376.py      body-line swap baseline, ZL (seedless)
    W/scripts/t1032_x376_it.py   the same with ZL3b-n replaced by IT2a-n
    W/scripts/t1032_x376b.py     placebo, 100 pseudo-first-line draws (seed 1)
    W/scripts/t1032_x376c.py     planted body rates and c|s class (seed 5)
    W/scripts/t1032_x376f.py     planted two-letter classes (seed 5)

`scripts/t1032_pre.py` stands in for the review's `pre.py` (sets `sys.argv` for imports).

## Time

Probe on the loaded Mac (load about 470): import 0.8 s, line load 1.7 s, one swaps call 0.23 s.
Each committed run takes well under a minute. The placebo is at most about 2,000 swaps calls, about 10 minutes.
The whole replay is under 1 hour, so no subset. Cap: 3000 s per command.

## Comparison

Scope: every number in results/t376/*.md, F384 and F390.
Output files are compared with `cmp`; findings figures are compared at their logged rounding.
Verdict by the issue's rule.
