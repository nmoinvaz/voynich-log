# T1295: independent recount of T563's measures

**Verdict: supported.** All 134 deciding rows of `checks.csv` pass, and the 35 other rows pass too.

The verdict holds under the reviewed code's conventions. Several are not stated in T563's plan (`unstated.csv`).

## What was recounted

- Edge excess, R and split share of the eight stored seed-780 texts, and of Voynich A and B from `ZL3b-n.txt`.
- The seed-780 changes, the 24 medians, the rho values and F641's figures. Entries for seeds 781-784 come from the
  stored table, since main does not keep those texts. The medians and rho rows check the aggregation for them.
- Shuffle-based values were checked twice: with my own draws (within 3 Monte Carlo standard errors) and by replaying
  the reviewed shuffle stream (exact).

| Text (seed 780) | Edge | R | Split share |
|---|---:|---:|---:|
| B p_h 0 / .05 / .1 / .2 | .235 / .302 / .339 / .411 | .136 / .177 / .203 / .248 | 22.0 / 32.2 / 35.2 / 41.4% |
| A p_h 0 / .05 / .1 / .2 | .117 / .198 / .260 / .328 | .060 / .112 / .150 / .195 | 14.7 / 20.8 / 25.6 / 35.0% |
| Voynich B | .250 | .138 | 41.2% |
| Voynich A | .138 | .084 | 33.2% |

Rho is .969 for all three measures in both sections. F641's B p_h .2 seed 780 edge excess, .41082767539500226,
is reproduced.

## Commands

Python 3.14 standard library, one process at `nice -n 10`, from the worktree root. The issue named Python 3.10 on
surface-laptop-4; this run was on macOS.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1295_blind.py ~/Source/voynich-log/dl` (`blind.log`, `blind.json`) | 0 |
| `python3.14 -I -B scripts/t1295_recount.py ~/Source/voynich-log/dl OUT`, twice | 0, 0 |
| `cmp` of `checks.csv` and of `recount.json` between the two runs | 0, 0 |
| `python3.14 -I -B scripts/t1295_explore.py TEXTS results/t1295` (exploratory) | 0 |

`TEXTS` is `results/t563` from commit c84f101, extracted with `git archive`.

## Unstated steps

`unstated.csv` lists them. The ones that matter:

- R does not divide the rule's edge measure by a within-word one. Its numerator pairs words across line breaks within a
  page, against five within-page word shuffles. Its denominator is raw within-word MI.
- R needs page boundaries, so it needs the `layout.json` files. The `lines.jsonl` texts alone do not give it.
- The edge excess uses 20 pair shuffles from `random.Random(0)`.
- The Voynich parser splits words at `<->` and drops any word with a character outside a-z.

The blind pass (`blind.json`) used my natural readings. Its edge and split share of the generated texts agree with the
deciding pass within draw noise. Its R does not, because R was defined differently. Its Voynich values differ through
the parser.

## Deviations

- Some rows of `findings.csv` and lines of the T448 report were seen before the counts, outside the permitted list.
  `plan.md` names them.
- `checks.csv` marks six unrounded Voynich rows and three F641 rows as deciding although `plan.md` does not name each
  one. All pass, so the verdict does not depend on them.

## Exploratory

All 40 texts from `sprite/t563` replay the stored edge, R and split share: 120 of 120, largest difference 3e-17
(`exploratory_40.csv`). This covers seeds 781-784, which the deciding rows take from the table. It decides nothing.

## Not checked

Reader shares, classifier controls and the byte reproduction of T546 and T557. These belong to the generator and reader.

## Text slips

- `scripts/t563_inner_lift_rerun.py:1` says the script is identical to T562's "except SEEDS, BAR and report strings".
  Lines 9-10 also override the ZL3b path, which `plan.md` does state.
- `scripts/t563_inner_lift_rerun.py:2` gives the usage as `t562_inner_lift_dose.py`.
- `results/t563/t563.md:38` (and the rows below) writes the change in split share as "+19.4%". It is percentage points.
- `findings.csv`, row F641: "B edge is nearest at p_h 0 to .05". Of the tested doses the nearest is 0 (.236 against
  .250); the Voynich value falls between 0 and .05.
