# T1389: recount of T141's paragraph-final glyph against the paragraph's usual line ending

Verdict: **supported**, under the loader as it ran when T141 was logged (letters inside `{...}`
deleted). The committed loader (T796, letters kept) reproduces the units, the re-paired shares,
the ratios and the p values but not the two match shares.

Plan: `plan.md`, written before any count. Blind pass: `first_pass.csv` (sha256 in
`blind_sha256.txt`), run before `t138_141.py` or `t130_133.py` was read. Two runs of both scripts
are byte-identical. Python standard library only, one process, ZL3b-n.txt only. The chant control
is out of scope and taken as printed.

## Result under the old loader (deciding rows)

| Language | Row | T141 | Mine | Tolerance | Result |
|---|---|---:|---:|---:|---|
| A | units | 207 | 207 | exact | pass |
| A | match share | 28.5% (59) | 28.5% (59) | exact | pass |
| A | re-paired | 23.4% | 23.46% | 0.52 pts | pass |
| A | ratio | 1.22 | 1.21 | 0.029 | pass |
| A | p | .032 | .030 | .031 | pass |
| B | units | 285 | 285 | exact | pass |
| B | match share | 26.7% (76) | 26.7% (76) | exact | pass |
| B | re-paired | 28.2% | 28.19% | 0.40 pts | pass |
| B | ratio | 0.95 | 0.95 | 0.017 | pass |
| B | p | .801 | .807 | .071 | pass |
| A, B | call: A 1.21 with p .030 is under both bars (1.3x, p < .01); B 0.95; A is above 1.1, so not refuted; so undecided | undecided | undecided | | pass |

11 deciding values, none failing. The exact null means (sum over glyphs of final count times modal
count, over n squared) are A 23.45%, B 28.12%, giving ratios 1.215 and .948. The call does not depend
on Monte Carlo draws: A's p of .030 sits 4 standard errors above the .01 bar, and the ratio against
the exact mean is below 1.3 in both languages.

## Committed loader (T796, brace letters kept), beside it

| Language | Units | Match | Re-paired | Ratio | p |
|---|---:|---:|---:|---:|---:|
| A | 207 | 29.0% (60) | 23.42% | 1.24 | .015 |
| B | 285 | 27.4% (78) | 28.54% | 0.96 | .754 |

The two match shares miss T141's 28.5% and 26.7% (A by one paragraph, B by two). The reviewed code
run as committed prints 29.0% / 23.3% / 1.24 / .018 and 27.4% / 28.5% / 0.96 / .742 (diagnostic,
`scripts/t1389_diag.py`); with its loader patched to delete brace letters it prints T141's table
exactly. The call is the same under both loaders. The failing cases are at scripts/t130_133.py:19
(`checks.csv`).

## Blind pass

The blind parse in plan.md failed 7 of 10 values (checks.csv): its tie rule (first glyph met)
gave A 33.8% and B 31.0%, and B had 284 units. T141 breaks ties by the smallest glyph
(`scripts/t138_141.py:46`), and drops words with a `?`, `@nnn;` or apostrophe
(`scripts/t130_133.py:20`). Those are plan defects, not failing checks.

## Unstated steps

See `unstated.csv`. The tie rule moves A from 33.8% to 28.5%, so T141's report and task row do not
fix its headline numbers without it. The rest move a match or two. The ablation, one step at a time,
is in `ablation.csv`; its baseline row counts text before any `<%>` as a paragraph (B 285), which
the blind pass did not (B 284).

## Files

`plan.md`, `first_pass.csv`, `blind_sha256.txt`, `ablation.csv`, `checks_raw.csv`, `checks.csv`,
`unstated.csv`, `README.md`; scripts `t1389_recount.py` (blind), `t1389_reviewed.py`,
`t1389_checks.py`, `t1389_diag.py`.

Run: `cd ~/v/vr && nice -n 10 python3 -I -B -u ~/w992/scripts/t1389_recount.py ~/w992/dl/ivtff/ZL3b-n.txt OUT`, then `t1389_reviewed.py` (same args), then `t1389_checks.py OUT`.

## Not tested

The chant control; any decoding; the 1.3x and .01 bars themselves.
