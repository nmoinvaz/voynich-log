# T1557: recount of T343 (stem-split lines as column blocks)

**Verdict: supported.** Every deciding value in results/t343.md and F343 matches within its tolerance.
Pair and page counts match exactly (452 on 87 for ZL3b; 465 on 90 for IT2a). The ZL control failed and the
IT2a control passed in the recount too, and the calls follow (control-failed; undecided).

| Value | ZL3b T343 | ZL3b recount | IT2a T343 | IT2a recount |
|---|---:|---:|---:|---:|
| Post-gap MI z | -1.33 | -1.20 | -2.74 | -2.70 |
| Post-gap O/E | 0.60 | 0.60 | 0.61 | 0.61 |
| Post-gap same-glyph z | -5.9 | -5.1 | -5.3 | -5.1 |
| Margin 5th pct z | 2.49 | 2.62 | 3.46 | 3.52 |
| Margin median z | 3.80 | 4.11 | 4.82 | 4.95 |
| Same-position median z | 0.67 | 0.77 | 0.57 | 0.72 |
| Same-position 95th pct z | 2.99 | 2.66 | 2.21 | 2.42 |
| Same-position O/E | 1.07 | 1.08 | 0.98 | 1.00 |

All rows with tolerances are in checks.csv.

## Caveat: the ZL gate is close to a coin flip

This does not change the verdict on T343's numbers, since the rule judges a one-draw gate by tolerance.
It does weaken the label "control-failed".

In the recount the ZL gate fails by 0.04 (2.62 against 2.66). Over 20 seeds of the reference draws
(gate_seeds.csv, added after the checks, not in the plan) the ZL gate passes in 7 and fails in 13. IT2a
passes in all 20. A passing ZL seed would give "undecided" (link z below the margin 5th percentile,
O/E below 0.9). So "the column question is not decided" holds either way.

## Text slips

1. scripts/t343_stem_columns.py:53 says the same-position reference has "one per post-gap pair". Line 59
   skips a pair with no candidate on its page. Each sample has 130 pairs for ZL3b against 452 post-gap
   pairs, and 133 against 465 for IT2a.
2. results/t343.md:3 says "200 matched reference samples". For the same reason the same-position samples
   (results/t343.md:9) are not matched in size. F343 does not mention it.

F353 already reads the IT2a O/E differently. This recount reproduces the logged numbers, not their reading.

## Unstated steps

unstated.csv lists each step, my guess, the code's convention and its effect. effects.csv reruns both
transcriptions with one step at a time switched back to the guess.

My first pass, from the plan alone (first.json), gave 456 pairs on 88 pages for ZL3b and a passing gate.
The differences come from unstated steps and one miss of mine: the T328 row says "A and B pooled" and I
kept all pages. Switched back one at a time, four guesses give a passing ZL gate: all pages, removed
apostrophes, the upper line's own word index in the same-position reference, and deleted `{...}` letters.
Each is one seed of a gate that flips by itself, so only the word index shows a clear shift (same-position
95th percentile 2.66 to 1.67).

T328's loader keeps `{...}` letters and has one commit, made before T343. No older loader was needed.

## Independence

- plan.md, then the first-pass script and counts (commit 6fa0e96c), were pushed before any T343 or T328
  code or T343 log was opened.
- Before that I read results/t343.md, results/t328*.md, the T328 and T343 rows, F343 and issue #1160.
- After it I printed the header of t343_stem_columns.py, then read it and t328_gap_junction.py whole,
  results/t343_it2a.md, the T343 logs, and matching lines of vx.py and song_check.py.
- T343 imports t328_gap_junction, which imports vx. I had read vx.py in earlier tasks. My plan's glyph
  rule is the same as vx's, so it is not an independent guess. I did not remember any T343 code.
- The recount imports only its own t1557 modules. It never ran T343 or T328 code.

## Commands

All from the worktree root, each under `nice -n 10`. All exited 0.

    python3.14 -I -B scripts/t1557_recount.py results/t1557/first.json > results/t1557/first.txt
    python3.14 -I -B scripts/t1557_reviewed.py results/t1557 > results/t1557/run1.log
    python3.14 -I -B scripts/t1557_gate.py results/t1557/gate_seeds.csv > results/t1557/gate.log

Each was run twice. `cmp` found first.json, first.txt, recount.json, checks.csv, effects.csv, run1.log
and gate_seeds.csv byte-identical.

## Setup notes

- Run on the Mac mini with Python 3.14, as the coordinator assigned, not surface-laptop-4 as the issue says.
- T343 names `voynich_20261028/data/`, which is not on this machine. The recount used
  `~/Source/voynich-log/dl/ivtff`; the exact counts agree.
