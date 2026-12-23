# T1610: does the line drift follow the pen, the room left, or the line as a unit of text?

**Verdict: mixed.** The positive control passes the gate, so IT2a was scored. No variable wins any of the three
pairs under the plan's rule (a unique largest z in at least 950 of 1,000 bootstraps, with a passed control). The
closest are room in ch/sh (933) and rel in o/qo (872, its control failed). Rule and choices: [plan.md](plan.md).

What the numbers do say: seg and ink never lead in IT2a. Only room and rel ever come first, and the data cannot tell
those two apart. That is a statement about the ranking, not a verdict for either account.

## Control (scored first)

Each variable's planted copy has the largest ZL3b z of its pair as target ([zl3b_z.csv](zl3b_z.csv), committed
before IT2a was read). Bar: the planted variable beats the other three in at least 900 of 1,000 bootstraps in at
least 18 of 20 draws.

| Pair | Target z | ink | seg | room | rel | Can win |
|---|---:|---:|---:|---:|---:|---|
| ch / sh | .2573 | 18 | 15 | 20 | 20 | ink, room, rel |
| o / qo | .1209 | 3 | 9 | 19 | 10 | room |
| t / k | .2234 | 18 | 17 | 20 | 20 | ink, room, rel |

Draws passed out of 20. Gate (at least 2 pairs with a variable that can win): passes, 3 pairs. Mean realized z of
the draws is within 8% of the target in every set ([control.csv](control.csv)). Mean planted wins per set are in
[control_draws.csv](control_draws.csv). No planted copy was won by another variable in 900 or more bootstraps.

Negative control (reported, not gating): copies with labels drawn at the observed share, independent of
position. Any variable reaching 950 wins: ch/sh 2 of 20, o/qo 1 of 20, t/k 0 of 20
([control_null.csv](control_null.csv)).

## IT2a (deciding)

| Pair | A / B tokens | Observed z: ink, seg, room, rel | Top variable | Wins of 1,000 (bar 950) | Control of top | Winner |
|---|---|---|---|---:|---|---|
| ch / sh | 4,838 / 2,703 | .181, .163, .275, .241 | room | 933 | passed | none |
| o / qo | 5,638 / 4,340 | .084, .024, .108, .124 | rel | 872 | failed, cannot win | none |
| t / k | 4,458 / 8,122 | .160, .127, .214, .212 | room | 551 | passed | none |

Wins of the others: ch/sh rel 67, ink 0, seg 0. o/qo room 128, ink 0, seg 0. t/k rel 449, ink 0, seg 0.
Because only two variables ever lead in a pair, room beats rel in 933, 128 and 551 bootstraps for the three pairs.
All bootstrap intervals are in [score.csv](score.csv).

Decision: physical variable wins 0 pairs, rel wins 0 pairs, so mixed. The physical variable named is none.

## Reported, not deciding

Currier language (same rule, eligible variables from the main control; [score_groups.csv](score_groups.csv)):

| Group | ch / sh | o / qo | t / k |
|---|---|---|---|
| A | room 942 | rel 338, ink 662 (neither can win) | room 987 (wins) |
| B | ink 646 | rel 907 (cannot win) | ink 930 |

Only A, t/k clears 950. Groups have no control of their own.

Reader variants ([score_variants.csv](score_variants.csv)), verdict mixed in both:

| Variant | ch / sh top | o / qo top | t / k top |
|---|---|---|---|
| Spaces count one glyph | room 913 | rel 935 (cannot win) | room 551 |
| Unreadable words keep their place | room 943 | rel 906 (cannot win) | room 564 |

ZL3b (exploratory, [score_zl3b.csv](score_zl3b.csv)): ch/sh room 832, o/qo rel 979 (cannot win), t/k room 832.
Also mixed.

## Commands

From the worktree root, Python 3.10.0 standard library, below-normal priority set inside the script. `<dl>` is the
IVTFF download folder.

| Command | Exit |
|---|---:|
| `python3 -B -s scripts/t1610.py selftest` | 0 |
| `python3 -B -s scripts/t1610.py zl3b <dl> results/t1610` | 0 |
| `python3 -B -s scripts/t1610.py time <dl>` | 0 |
| `PYTHONHASHSEED=0 python3 -B -s scripts/t1610.py control <dl> results/t1610` | 0 |
| `PYTHONHASHSEED=0 python3 -B -s scripts/t1610.py score <dl> results/t1610` | 0 |
| `bash scripts/t1610_repeat.sh <dl> results/t1610 <scratch>` | 0 |

Timing: 20 bootstraps on ZL3b took about 0.1 s, so about 5 s per 1,000-bootstrap set. The control (300 sets) took
about 50 min on this laptop shared with two other runners; the score run about 2 min.

The repeat remakes `control` and `score` under `PYTHONHASHSEED=1` into a scratch folder (the first run used 0)
and compares all 10 outputs with `cmp`. All 10 are byte-identical. The code uses no set or hash order, so no
spread across hash seeds exists to report.

## What the plan got wrong, and both readings

- **seg could not win anywhere.** In a line with no drawing gap seg equals ink, and about 15% of paragraph
  lines carry a gap (636 of 4,118 `P` lines). The control fails for seg in all three pairs (15, 9, 17
  of 20) whatever the manuscript holds, so the plan's four-way ranking cannot support or exclude a "restart after
  each gap" account. The plan did not check that before fixing the rule. No bar was changed.
- **o/qo has a small target.** The largest ZL3b z is .121. Only room passes there; ink, seg and rel fail. The
  manuscript's top variable in that pair is rel (872), one that cannot win. Reading the control bar as lenient
  would not change the verdict: 872 is below the 950 bar either way.
- **The 95% bar is tight for a two-way contest.** A planted room effect wins 999 of 1,000 bootstraps on
  average in ch/sh, yet the observed room wins 933. The observed z for room and rel are .275 and .241, and their 95%
  intervals (.220 to .329 and .195 to .287) overlap. Room against rel is not settled by 4,000 lines.
- **One departure from the issue's wording.** The plan called a failed gate control-failed in place of
  undecided. The gate passed, so it did not matter.
- **This measures where words sit.** No cause, reading or meaning follows. ZL3b and IT2a transcribe the same
  pages, so the ZL3b-sized plants say nothing about an effect smaller than that size.

## Files

| File | Content |
|---|---|
| [plan.md](plan.md) | rule, controls, bars, choices |
| zl3b_z.csv, tokens_zl3b.csv | ZL3b z per pair and variable, token counts |
| control.csv, control_draws.csv, control_null.csv, tokens_it2a.csv, gate.txt | control |
| score.csv, score_groups.csv, score_variants.csv, score_zl3b.csv, verdict.txt | scores |
