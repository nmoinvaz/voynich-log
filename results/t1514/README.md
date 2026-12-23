# T1514: recount of T685 (#1117)

**Refuted, on two statements in F770. Every computed result of T685 reproduces.**

Under the conventions of T685's code, all counts, shares, expectations, exact p values, exact
probabilities, gate counts, gate outcomes and the six verdicts match. All 480 logged trials match
too. F770 itself has two failing statements (`findings.csv:771`):

| F770 says | Recount | Should read |
|---|---|---|
| hand 3 `ch` share 1.8% | 27 of 1,544, 1.7487% | 1.7% (`tables.md` and the graph are right) |
| hand 3 "opens half its later lines with y" | 192 of 888 later lines, 21.6% | half of hand 3's later-line y-words open a line |

The first looks like rounding twice: 1.7487% to 1.75% (`results/t685/README.md:25`), then to 1.8%.
It fails the rule on its own, so the call does not depend on how the second is read. Neither changes
a test result.

| Rows in `checks.csv` | Count | Failing | Failing under blind choices |
|---|---:|---:|---:|
| Deciding | 741 | 2 | 88 |
| Other (480 trials x 4, README prose) | 1,930 | 0 | 619 |

## Unstated steps

T685's reports leave these open. `unstated.csv` has each toggle's effect. None changes a verdict.

| Step | T685's code | Blind count | Effect of the blind choice |
|---|---|---|---|
| `<~>` | joins the two words | separates them | ZL hand 2: 445 y-words for 442, share 33.48% for 33.71% |
| page fRos | skipped: the page pattern wants `f<n>r` or `f<n>v` | read | ZL hand 4: 7 later lines for 0; its cells stay untestable |
| line with no readable word | dropped with its paragraph mark | same drop | none |
| gate starting order | sorted initial glyphs | sorted words | 3 unplanted counts move by 1 |

The blind count also agreed with the code on three other open steps: only pages with `$L` are read,
`<->` separates words and a word outside a-z is dropped. `unstated.csv` shows what each would move.

The blind counts (`blind.json`) matched all of IT2a's hand table and ZL hands 1, 3 and 5. They
differed on ZL hand 2, hand 4 and the pooled ZL calibration:

| Pooled ZL, words / opens | T685 | Blind |
|---|---:|---:|
| y | 1,459 / 577 | 1,462 / 577 |
| t | 661 / 217 | 664 / 218 |
| ch | 4,801 / 137 | 4,805 / 138 |

## Text slips in T685

Besides the two above:

- "Hand 4 has no later lines" (`findings.csv:771`, `results/t685/README.md:26` and `:51`) holds
  only for this reader. ZL3b gives fRos `$H=4 $L=B` and paragraph text, with 7 later lines. IT2a has
  no page of that name.
- "All lines remain in the pooled check" (`results/t685/README.md:54-55`): the fRos lines are in
  neither the hand tables nor the pooled check, and the 32 excluded lines do not count them.

## Commands

Run from the repository root with `ivtff` = `~/Source/voynich-log/dl/ivtff`. These files are
byte-identical to the copy T685's commands name. Each command ran twice; all exit 0, and `cmp` of the
two outputs exits 0.

| Command | Output |
|---|---|
| `nice -n 10 python3.14 -I -B scripts/t1514_recount.py ivtff` at `92a7c120` | `blind.json` |
| `nice -n 10 python3.14 -I -B scripts/t1514_recount.py ivtff code` | `recount.json` |
| `nice -n 10 python3.14 -I -B scripts/t1514_check.py ivtff` | `checks.csv`, `unstated.csv`, `check.log` |

The script has since gained the toggles. Its default run gives the values in `blind.json`; only the
`options` block has more keys.

## Independence

- `plan.md` and the blind counts were committed and pushed before any T685, T668 or T632 script was
  opened. None was run at any time.
- One ledger search also printed findings rows outside the allowed list. `plan.md` names them.
- T685's imports include `zl_lines`, `vx.py` and `mx.py`, which the recounter had read for other
  tasks. `fold.py`, also read before, is not among them.
- The recounter did not remember T685's code from an earlier task.
- The reports print the target values, so the recount was not blind to them.
