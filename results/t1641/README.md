# T1641: independent recount of T1624

**Verdict: supported.** Every deciding value of T1624 reproduces within the tolerance fixed in
[plan.md](plan.md), and the call follows. Away from the first and last word, `ch` and `t` words sit further
right than their `sh` and `k` twins among words after the same last glyph. T1624's committed script gives
its six committed files byte for byte.

The control behind it is weaker than the logged 20 and 19 of 20 suggest. On this recount's own seeds the
planted passes are 17 (ch/sh) and 17 (t/k), one under the bar of 18. The count rule takes these as
matching T1624, so the gates stand. Read on own draws alone, both pairs would be undecided and the call
control-failed.

## Deciding values (IT2a)

| Value | Logged | Recount | Tolerance | Pass |
|---|---:|---:|---:|---|
| ch/sh tokens, move probability | 4,144, .269 | 4,144, .269 | exact | yes |
| o/qo tokens, move probability | 4,954, .294 | 4,954, .294 | exact | yes |
| t/k tokens, move probability | 4,601, .294 | 4,601, .294 | exact | yes |
| ch/sh mean planted D | +0.0309 | +0.0298 | .01206 | yes |
| o/qo mean planted D | +0.0314 | +0.0290 | .01195 | yes |
| t/k mean planted D | +0.0315 | +0.0283 | .01000 | yes |
| ch/sh planted, unplanted passes | 20, 0 | 17, 0 | 7.93, 4.36 | yes |
| o/qo planted, unplanted passes | 17, 0 | 15, 0 | 10.54, 4.36 | yes |
| t/k planted, unplanted passes | 19, 0 | 17, 0 | 7.98, 4.36 | yes |
| ch/sh stratified, unstratified D | +0.0513, +0.0513 | +0.0513, +0.0513 | exact | yes |
| t/k stratified, unstratified D | +0.0437, +0.0440 | +0.0437, +0.0440 | exact | yes |
| ch/sh, t/k share | 1.000, 0.994 | 1.000, 0.994 | exact | yes |
| the four p of ch/sh and t/k | .0001 | .0001 | .00045 | yes |
| mid-line words, unreadable previous | 25,726, 40 | 25,726, 40 | exact | yes |
| outcomes | place, undecided, place | place, undecided, place | gate by count rule | yes |

The GC2a stratified and unstratified D, shares and T1607-style D, the IT2a ending shares, the signs after
`y n l r` and the three o/qo misses in T1624's own run all reproduce. GC2a o/qo stratified p is .0002
against .0001, within .00062. Its null 99th percentile is +0.0227 against +0.0238 (different draws, not
judged). All rows are in [checks.csv](checks.csv).

## How often the gate passes (exploratory, not deciding)

4,000 planted copies per pair, each judged against the manuscript-position null in place of its own
([power.json](power.json)).

| Pair | Copy passes | Gate (18 of 20) passes |
|---|---:|---:|
| ch / sh | 91.1% | 73.9% |
| o / qo | 82.2% | 28.1% |
| t / k | 90.8% | 72.4% |

With fresh seeds, at least two gates would pass in roughly two runs of three, taking the pairs as
independent. The observed D (+0.051 and +0.044) are well above the null 99th percentile (+0.019), so the
weakness is in the fixed plant of +.03 and the bar, not in the measured drift.

## Blind table

[blind.csv](blind.csv) was pushed before any T1624 or T1607 script was opened: 89 rows, 27 fail.
Two twin rules that the reports leave open were guessed wrong: `ch` for `sh` at any position, and `t` for
`k` only where `t` is its own glyph. GC2a `@nnn;` codes were also kept rather than dropped. That moved
the IT2a ch/sh and t/k counts and D, and most GC2a values. With the gates read literally it also gave
`control-failed`. Under the code's three rules every exact value matches.

## Steps the reports leave open

Full list with code lines in [unstated.csv](unstated.csv). The T1607 plan sends the twin rule to T1600's
plan, which states it; neither T1624 report does.

| Step | Code | Changes a printed number |
|---|---|---|
| ch/sh twins | only the initial `ch` | yes |
| t/k twins | any one `t`, inside `cth` too | yes |
| GC2a `@nnn;` codes | unmapped, so the word is dropped | yes, GC2a only |
| copy seeds and draw order | pair named `ch`, `o`, `t`; a draw for every A token | planted rows only |
| apostrophes, `[a:b]`, braces | removed or resolved | no, none in either file |
| cell order, tokens pooled, ties, q99 index, T1607 weights | as in unstated.csv | no |

## Departures

The issue's runner line names Windows and Python 3.10. This run used macOS and Python 3.14, standard
library, one process.

## Text slips

None found in T1624's or T1607's files. One omission: `results/t1624/plan.md:34` says words with `?` or
`!` are dropped and does not say that unmapped v101 units, `@nnn;` codes included, drop a word too.

## Commands

From the repository root. `<dl>` is the download folder, `<scratch>` a temporary folder.

| Command | Exit |
|---|---:|
| `env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1641_recount.py <dl> results/t1641` | 0 |
| the same with seed 1 into `<scratch>` | 0 |
| `python3.14 -B -s scripts/t1641_blind.py results/t1641/values.json results/t1641/blind.csv` | 0 |
| `python3.14 -B -s scripts/t1641_final.py steps <dl> results/t1641/steps.json` | 0 |
| `bash scripts/t1641_run.sh <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1641_checks.py <scratch>` | 0 |
| `python3.14 -B -s scripts/t1641_power.py <dl> results/t1641/power.json` | 0 |

`t1641_run.sh` makes the final values under hash seeds 0 and 1, then runs T1624's `check` and
`t1624_repeat.sh` on a copy of commit ea7f9495 ([run.log](run.log)). The recount, the blind table, the
steps, the checks and the power file were each made twice and compared: all byte-identical. Every loop is
over a sorted list or file order, so two seeds were used.
