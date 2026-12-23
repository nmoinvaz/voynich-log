# T1397: independent recount of T193 and T194

**Verdict: supported.** All 49 compared rows in `checks.csv` match, and both calls follow (F195
and F196 refuted). There is no failing case.

The match holds under the reviewed code's convention, not under my first reading. The report and
task rows do not state the glyph unit or what a stem's forms are.

## Deciding values

| Value | Logged | Recount | First reading (blind) |
|---|---:|---:|---:|
| T193 `-iin` share, `-m` stems in a | 33.6% | 33.6% | 49.5% |
| T193 `-iin` share, other stems in a | 36.1% | 36.1% | 54.0% |
| T193 weighted difference | -1.8 | -1.8 | -3.5 |
| T194 A change | +2.4% | +2.4% | +1.8% |
| T194 A p | .0645 | .0684 | .1354 |
| T194 B change | -.5% | -.5% | -.5% |
| T194 B p | .3703 | .3695 | .3526 |

The p values are within 4 standard errors (.023 for A, .044 for B). Under the reviewed draw
scheme (2,000 draws, seed 1) my code gives .0645 and .3703 exactly (`replay.csv`).

No call depends on the reading:

- T193: 240 readings give a weighted difference of -11.5 to +4.9, against the 15-point bar.
- T194: 120 readings per language give changes of +1.2% to +4.7% in A and -.9% to +.4% in B.
  None reaches +5% or -5%.

## Loader

The logged values reproduce with the committed loader, which keeps letters inside `{...}`.
Deleting them misses several cells: `a` other share 36.0, `o` `-m` share .7, A change +2.3%, B
384 lines and B p .29. Those values are in the `recount_braces_deleted` column of `checks.csv`.

## Unstated steps

`unstated.csv` gives each step's effect when it alone is put back to the blind reading.

| Step | Reviewed convention | Effect of the blind reading instead |
|---|---|---|
| Glyph unit | `ch sh cth ckh cph cfh` count as one | T194 before-glyph means rise by about 4.4; A change +1.8% |
| Forms of a stem | every longer mid-line word starting with the stem | T193 shares rise (a: 49.5 and 52.8); the `y` row disappears |
| Ending length | 1 to 6 letters | three T193 shares move by .1 or .2 |
| Small groups | left out under 20 mid-line forms on either side | none |
| Paragraph marks | also starts at an `@` locus and each new page; final is the group's last line | B p .341 for .369 |
| One-word other lines | left out | A p .067 for .068 |
| Sign-flip test | two-sided, 2,000 draws, seed 1 | the plan had 100,000 draws, seed 1397 |

Dropping words not all `a-z` is stated by F196 for T194. For T193 it is unstated and the blind
reading already did it. Keeping them would give 500 stems in a and a weighted difference of -1.9.

The T193 table lists 624 of the 625 `-m` stems. The one ending in `g` has no other stem to match.

## F196's caveat

With non-a-z words kept I get 386 lines and p .198 (.189 under the reviewed draw scheme),
against the stated 386 and .18. The tolerance assumes 2,000 draws, since T1320's draw count was
not read. These two rows do not decide. The caveat's "768 readings" and its F086 rates were not
recomputed.

## Text slips

None found in T193's and T194's report sections, task rows or findings.

## Independence

`plan.md` (a31fa76e) and the blind counts (036f3264) were pushed before `scripts/t193_200.py` or
any loader was opened. No T193 log was read. The reviewed scripts were read afterwards and never
imported or run.

Exposure: I had read `t156_161.py`, `zl_lines`, `vx.py`, `t170_176.py`, `t162_169.py`,
`t130_133.py` and `t184_192.py` in earlier tasks. None is T193's or T194's script, but `vx.py`,
`zl_lines` and `t156_161.py` are among its imports. My blind parse did not follow their glyph
unit.

## Departures from the issue

Run on the Mac mini with Python 3.14 at `nice -n 10`, as the coordinator's brief set, not on
surface-laptop-4 with Python 3.10.

## Commands

`D=~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`; each line was run twice, the second time into a
fresh `mktemp -d` folder.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1397_recount.py $D results/t1397` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1397_judge.py $D results/t1397` | 0 |

All seven output files are byte-identical between the two runs (`cmp`).
