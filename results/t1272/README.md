# T1272: independent recount of T742 (F837)

**Verdict: supported.** All 32 deciding rows of `checks.csv` match, and so do the other 181.
The match needs T742's parse steps where its plan is silent. One F837 count, 260 CD2a gaps,
also differs from the plan's own wording (see "Text slips").

## Main numbers

| Reading | Observed | Expected | O/E | Interval, T742 | Interval, recount | p | Gate |
|---|---|---|---|---|---|---|---|
| FG2a | 636 | 367.4 | 1.73 | 1.64-1.82 | 1.640-1.822 | .0001 | 20 of 20 |
| CD2a | 427 | 243.8 | 1.75 | 1.63-1.86 | 1.644-1.862 | .0001 | 20 of 20 |

| Check | T742 | Recount |
|---|---|---|
| FG2a map agreement | 2,338 of 2,362 (.990) | 2,338 of 2,362 |
| CD2a map share | .973 | .973 (1,344 of 1,382) |
| CD2a gaps on a ZL gap line | 258 of 260 (.992) | 258 of 260 |
| ZL3b total, rows as T343's | 647 | 647, 3,311 equal rows |
| IT2a total | 648 | 648 |
| ZL3b post-stem total | 49 | 49 |
| Reference O/E: ZL3b, IT2a, GC2a | 1.70, 1.73, 1.72 | same |
| Every pair above 1.3 | yes | lowest 1.362 (IT2a y>o) |

The CD2a lower bound is the closest call: 1.63 printed against 1.6442, tolerance .0158.

## First pass and unstated steps

The counts under `plan.md` alone were pushed in commit 3d56af34, before any T742 code was opened.
They are now `counts_plan.json`. FG2a matched at 636. CD2a read 428, ZL3b 648 and GC2a 645, with more rows in
every reading. `unstated.csv` lists each step and `effects.csv` its effect alone.

| Step | T742's code | Effect on the deciding numbers |
|---|---|---|
| `@` locus starts a paragraph | yes | CD2a total 428 to 427, expected to 243.8; FG2a expected to 367.4 |
| Page fRos dropped | yes | ZL3b total 648 to 647; GC2a 645 to 644 |
| `<~>` joins tokens (I misread the plan) | yes | FG2a map 2,342 of 2,366 to 2,338 of 2,362 |
| `<->` with no word before it counted | yes | CD2a gaps 259 to 260 |
| Post-gap word needs a word before the gap | yes | post-stem expected 31.33 to 31.36 |

## Text slips in T742's files

1. `results/t742/plan.md:112` says a gap is a `<->` "between tokens". `scripts/t742_pairs.py:206`
   counts every `<->`, including the one that opens `f42v.16` (`dl/ivtff/CD2a-n.txt:1192`).
   By the plan's words CD2a has 259 gaps, 258 on ZL gap lines (.996), not 258 of 260 (.992).
   This is in `results/t742/t742.md:137`, `:139` and F837 (`findings.csv:838`). The copy decision
   (90% or more) is the same either way. I judged it under the code's convention, as `plan.md` here
   fixed. A strict reading of "260 follows from the stated rule" would fail on this one line.
2. Page fRos has `$L=B` (`dl/ivtff/ZL3b-n.txt:5253`), so `results/t742/plan.md` would keep it.
   The page pattern at `scripts/t742_pairs.py:39-40` and `scripts/t328_gap_junction.py:18` drops it
   without saying so. FG2a and CD2a have no fRos paragraph lines. With fRos the ZL3b and GC2a
   references would be 648 and 645, O/E unchanged at two decimals.

## Independence and limits

* Before the counts were pushed I read only the issue, T742's `plan.md`, `t742.md`, `freeze.txt`,
  F837, the data files and `results/t442/t442b_tables.json` (the map the plan names). I had not
  seen T742's code.
* After that I read T742's script, the helpers it imports and `score.json`. `t1272_checks.py`
  imports T343 and T328, not T742, to compare the ZL3b rows.
* The four hashes in `freeze.txt` match the current files. Git holds T742 in one commit, so the
  order of hashing and scoring cannot be checked. "Rerun: score identical" was not checked.
* The gate cuts for GC2a (400 against 399) and CD2a (264 against 265) failed an exact test at
  first. A cut comes from draws, so I then gave it 3 standard errors, a tolerance `plan.md` had not
  set. Neither cut is in F837 or decides anything.
* Not compared: the gate's mean plant, completed and false-positive columns, the unit-to-EVA
  columns of the map tables, and `t742.svg`.
* Ran on macOS with Python 3.14, per the coordinator, not surface-laptop-4 with 3.10.

## Commands

From the worktree root, each as `nice -n 10 python3.14 -I -B`, with `D=~/Source/voynich-log/dl/ivtff`
and `T=results/t442/t442b_tables.json`. O is `results/t1272`.

| Command | Exit |
|---|---|
| At 3d56af34: `scripts/t1272_recount.py $D $T $O/counts.json > $O/recount.log` | 0 |
| `scripts/t1272_recount.py $D $T <scratch>/plan.json plan` | 0 |
| `scripts/t1272_recount.py $D $T $O/counts.json > $O/recount.log` | 0 |
| `scripts/t1272_steps.py scripts $D $T $O/effects.csv` | 0 |
| `scripts/t1272_checks.py "$PWD" $D $O/checks.csv > $O/checks.log` | 0 |

The last three ran twice; `counts.json`, `recount.log`, `effects.csv`, `checks.csv` and
`checks.log` are byte-identical (`cmp`). `t1272_checks.py` first exited 1, because T328's imports
read `sys.argv`; the script now sets it.

`counts_plan.json` and `recount_plan.log` are the first row's outputs, renamed. The current script
with `plan` gives the same values, plus the `cut_se` field added later.
