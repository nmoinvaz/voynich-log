# T1470: recount of T419e

## Verdict: supported

All 274 deciding rows pass under the reviewed code's conventions (checks.csv). The control
outcomes, readings and verdict line of t419e.md follow, and so do the statements of F461 that
rest on computed values. The 32 T412e rows reported beside also pass.

The loader as T419e ran keeps the letters inside {...}. The committed loader is the same one,
so there is no separate logged loader here.

| Row | T419e ZL / IT2a | Recount ZL / IT2a |
|---|---|---|
| i z, all B | -0.8 / -0.9 | -0.82 / -0.91 |
| e z, all B | 8.9 / 8.9 | 8.96 / 8.61 |
| i z, herbal B | 0.5 / 1.8 | 0.52 / 1.81 |
| e z, herbal B | 0.4 / 0.4 | 0.46 / 0.39 |
| i bound, down | 0.93 / 0.94 | 0.932 / 0.931 |
| i bound, up | 1.05 / 1.05 | 1.050 / 1.051 |

Pages, tokens and Voynich O/E per hand match exactly. The e z tolerances are wide (about 1.3 to
1.6) because the null is skewed; both values stay far above the bar of 5.

Two s* values differ and count as matching, because the shares that cross .80 are within
tolerance. ZL e herbal B "up" is .30 in the report and .40 here. ZL i herbal B "down" is .60 in
the report and .40 here. Neither changes a pass or a call, since both cells fail either way.

## Beside the verdict

- Blind first pass (blind_committed.json, braces kept): 6 deciding rows fail, all exact ZL counts
  or O/E. The cause is <~>, which the reviewed loader removes and the blind pass split.
- Blind pass with brace letters deleted (blind_logged.json): 6 deciding rows fail, all ZL exact.
- Exploratory, run after reading the code (beside_nobrace.json): reviewed conventions with brace
  letters deleted. 5 exact ZL rows fail and every call holds.

"Blind logged" in the file name was the guess, made before reading the code, that the logged
loader deleted brace letters. It did not.

## Order of work

plan.md was committed and pushed first, then the blind pass, then the code was read. Before the
blind pass only docstrings of the forbidden scripts and of two of their imports were read. Lines
of STRUCTURE.md and ledger rows outside the listed files were also seen; plan.md names them.

## Commands (all exit 0)

Run from the repository root with python3.14, under nice -n 10. DL is ~/Source/voynich-log/dl/ivtff.

    scripts/t1470_recount.py DL results/t1470/blind_logged.json --loader logged
    scripts/t1470_recount.py DL results/t1470/blind_committed.json --loader committed
    scripts/t1470_recount.py DL results/t1470/judged.json --loader committed --gaps code --words letters
    scripts/t1470_recount.py DL results/t1470/beside_nobrace.json --loader logged --gaps code --words letters
    scripts/t1470_check.py results/t419e/t419e.md results/t412e/t412e.md results/t1470/RUN.json CHECKS.csv SUMMARY.txt

The judged recount and its check were each run twice; cmp found the JSON and the CSV identical.
The blind JSON files were written before the --gaps code and --words options existed. A rerun with
the final script gives the same cells; only the recorded arguments differ.

## Unstated steps

See unstated.csv.

## Text slips

- findings.csv:462 (F461) says "e runs differ by hand across B (z 8.9, as T412e)". T412e reports
  8.7 in both transcriptions (results/t412e/t412e.md). 8.9 is T419e's own value.
- findings.csv:462 (F461) says "hands 2 and 3 do not differ". The statistic runs over hands 2, 3
  and 5 together; no test of hand 2 against hand 3 alone was run.
- findings.csv:462 (F461) says "hand 5 is too small to bound". t419e.md has no hand 5 plant and
  does not say this; only hand 3 was planted.
- results/t419e/t419e.md:23,25,27,29 give a reading, "no hand habit as large as the bound", for
  herbal B cells whose controls failed and have no bound. The verdict line (31) calls them
  control-failed.
- results/t419e/t419e.md:22,26 print a bound beside "hand habit". The rule defines the bound only
  for the no-habit reading.
- results/t419e/t419e.md:3 does not state the 2000 shuffles of the Voynich z, the .80 and .90 bars
  for s* and pass, or the z bars of the reading.
