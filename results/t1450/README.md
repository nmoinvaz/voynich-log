# T1450: recount of T422b

**Verdict: supported.** All 36 deciding values match under the reviewed code's conventions. The margin
holds and the stem stays undecided. All four control outcomes pass.

| Cell (non-final gap lines) | T422b | Recount | Blind pass |
|---|---|---|---|
| k1m OR (95% CI) | 2.59 (1.73 to 3.88) | 2.59 (1.71 to 3.89) | 2.21 (1.53 to 3.23) |
| k1m rate (n) | .153 (477) | .153 (477) | .151 (482) |
| k1s OR (95% CI) | 1.40 (.93 to 2.16) | 1.40 (.89 to 2.12) | 1.30 (.85 to 1.99) |
| k1s rate (n) | .088 (578) | .088 (578) | .088 (590) |
| reference rate (n) | .069 (15166) | .069 (15166) | .069 (15835) |
| A k1s / B k1s OR | 1.81 / .86 | 1.81 / .86 | 1.55 / .87 |
| recto / verso k1m OR | 2.14 / 2.49 | 2.14 / 2.49 | 2.05 / 2.50 |

The blind pass gives the same two readings. The logged values come from the committed code, which keeps
the letters inside {}. No older loader is needed. With the letters deleted, k1m is 2.62 and k1s 1.49.

## Checks
296 rows in checks.csv, 36 deciding, none of which fails. Three other rows fail, all on the design note
"68 of 528" (F478 caveats, results/t422/SUMMARY.md:11, scripts/t422b_stem_squeeze.py:15-16). No committed
code computes it. The recount gets 141 of 521, or 76 of 521 with the reference from lines without gaps.

Control runs are compared with the mean of 200 recount runs, as plan.md states. The recount's first ten
negative k1s runs read supported once (T422b: 0), within the bar of 1.

## What was read before the blind pass
The sources in plan.md, including the docstring of scripts/t422b_stem_squeeze.py and not its code.
T418d's report gives no held-out line list, and T418c's parser was not opened, so parsing was guessed.
The blind pass is blind.json, committed before any reviewed code was opened.

## Commands (all exit 0)
    python3.14 -I -B scripts/t1450_recount.py <ZL3b-n.txt> results/t1450/recount.json
    python3.14 -I -B scripts/t1450_checks.py . results/t1450/recount.json results/t1450/checks.csv
    python3.14 -I -B scripts/t1450_unstated.py <ZL3b-n.txt> > results/t1450/unstated_effects.csv

Run at nice 10, one process. Repeat runs of all three were byte-identical (cmp). blind.json holds the
first script's output; recount.json repeats its ORs under "blind" (letters kept) and "blind_drop".

## Unstated steps
unstated.csv lists them. unstated_effects.csv reverts the parsing ones singly (exploratory).

## Text slips
1. scripts/t422b_stem_squeeze.py:12-13 and results/t422b/t422b.md:3 say the reference holds gap-line
   spaces away from the gap and line ends. The code (lines 55 to 58) also leaves out the k2s spaces. With
   them kept, k1m is 2.22, not 2.59.
2. scripts/t422b_stem_squeeze.py:19 says the controls shuffle over reference, k1m and k1s. Line 108
   shuffles over k2s and kp too.
3. scripts/t422b_stem_squeeze.py:17 gives 1000 bootstrap draws. Line 112 runs the controls with 500, and
   the report does not say so.
4. results/t422b/t422b.md:27, 31, 35 and 39 (kp rows) leave out every space already counted as k1m, k1s or
   k2s: 328 of 524 spaces in the scored layout. Neither the report nor the docstring says so.
5. findings.csv:479 (F478) cites T422e's 5+ OR of 1.85 without saying T422e was control-failed.
