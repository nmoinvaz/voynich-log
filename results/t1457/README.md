# T1457: independent recount of T421a (issue #1060)

**Verdict: refuted by the frozen rule, on one call. T421a's conclusion that `g` is not a form of `m` stands.**

All token counts, log-likelihoods, winners and per-feature winners match to the last digit, and all draw-based values
match within tolerance. One control call does not follow. ZL A passes in my judged run: other source .10, on the .10 bar.
T421a has it fail at .15. Its other-source rate over 20,000 draws is .107, so a 200-draw run passes 43% of the time.

## Deciding rows

112 of 115 pass. The three failures are one cause (`checks.csv`):

| Report line | Item | Report | Recount |
|---|---|---|---|
| `results/t421a/t421a.md:10` | ZL A control call | FAIL | pass |
| `results/t421a/t421a.md:21` | ZL A reading | not scored | behaves like `y` |
| `results/t421a/t421a.md:64` | verdict A | not scorable (ZL fail, IT2a fail) | not scorable (ZL pass, IT2a fail) |

The A verdict stays "not scorable" because IT2a A fails. Reported, non-deciding rows: 62 of 62 pass.

## Controls (report / recount)

| Cell | m plant | Fit bar | Other source | Own sign |
|---|---|---|---|---|
| ZL A+B | .99 / .99 | -6.15 / -6.24 | .01 / .02 | .00 / .00 |
| ZL A | .92 / .84 | -6.54 / -6.61 | .15 / .10 | .10 / .12 |
| ZL B | 1.00 / .98 | -5.90 / -5.99 | .00 / .02 | .00 / .00 |
| IT A+B | .95 / .94 | -6.52 / -6.60 | .04 / .02 | .12 / .10 |
| IT A | .62 / .60 | -7.17 / -7.15 | .14 / .14 | .66 / .66 |
| IT B | .98 / .97 | -6.18 / -6.16 | .03 / .01 | .01 / .01 |

## Diagnostics (not judged, `diag/`)

- `replay.txt`: drawing in the reviewed code's order from seed 4211 gives every printed control value and support share.
  Only the draws differ.
- `long.txt`: 20,000 draws per cell. ZL A: plant .887, other .107, own .096. Its long-run call is fail, as logged.
  The other five calls pass or fail in at least 99.9% of 200-draw runs.
- `toggles.txt`: effect of each unstated convention (`unstated.csv`).
- `negative_control.txt`: a report copy with one altered LL and one altered support fails on both.

## Loader

`t328_gap_junction.lines` has not changed since before T421a was logged, so there is one loader to judge.

## Notes

- F470's "refuted" rests on the docstring's falsification clause. The same docstring's reading rule gives "undecided".
  The report says both.
- "m follows `a` or `o` in 89% to 93%" matches (IT2a 89%, ZL 93%).
- The word examples in the report's last paragraph were not checked. Its spot counts were.

## How independent

- Read before the blind pass: the issue, the report, the T421 task row, F470 (F471 and F087 rows beside it), and the
  T421a lines of the closing comment on #46. The report already shows every target number.
- Blind pass (`blind/`, commit 8b74a444) used my own guesses. Token counts for `g` and the IT2a glyph-before table matched.
  The log-likelihoods and winners did not: binning, pooled-cell scoring and the candidate rule are not in the report.
- The judged pass takes those conventions from the reviewed code, so the match is fitted on them.
  `scripts/t1457_recount.py` is my own code and imports nothing of the target's.
- The plan and blind commits were made in order but pushed together: the first push failed unnoticed.
  The push came before I opened the reviewed script.
- The plan's "refuted" line names a failing value. The issue's rule also covers calls, and the plan lists the pass call
  among the deciding rows, so the ZL A call is judged as failing.

## Run

```
python3 -I -B scripts/t1457_recount.py ../../voynich-log/dl/ivtff results/t1457/judged
python3 -I -B scripts/t1457_compare.py results/t421a/t421a.md results/t1457/judged/recount.json results/t1457/checks.csv
python3 -I -B scripts/t1457_diag.py ../../voynich-log/dl/ivtff replay|long|toggles
```

Python 3.10.0, standard library, one process, below-normal priority. Solver 73d38a1c, not used.
