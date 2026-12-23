# T1675: does a page that leans to sh also lean to qo and k?

**Verdict: control-failed.** The question was not tested. Once words that sit in two twin lists are
dropped, no page has a t/k score, so two of the three correlations do not exist. The forecast gate
fails before any copy is drawn. No page score and no correlation of the manuscript was computed, so
nothing here speaks for or against one state moving the three choices.

## Deciding values (`IT2a`)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Pages shared by ch/sh and o/qo | 21 | at least 3 | yes |
| Pages shared by ch/sh and t/k | 0 | at least 3 | no |
| Pages shared by o/qo and t/k | 0 | at least 3 | no |
| Forecast: planted copies with p below .01 | not drawn, no statistic | at least 970 of 1,000 | no |
| Positive control | not run | at least 18 of 20 | |
| Negative control | not run | at most 1 of 20 | |
| p of the mean r | not computed | < .01 supported, > .05 refuted | |

`ZL3b` (exploratory) fails the same way: 20 pages shared by ch/sh and o/qo, 0 and 0 with t/k.

## Why

42 words sit in two of the twin lists, such as `okaiin` (o/qo and t/k). They are most of the common
o/qo and t/k words. Both sides survive the drop in 17 of 19 ch/sh twins, 3 of 23 o/qo twins and 3 of
25 t/k twins. In `IT2a` the drop takes 4,450 of 9,642 mid-line twin tokens. It leaves 4,000 for
ch/sh, 847 for o/qo and 345 for t/k.

A page needs `V` of at least 2 in a pair to have a score. The largest t/k `V` on any page is then
1.84 in `IT2a` and 1.64 in `ZL3b`.

Counts only, computed after the failed gate (`counts.json`, not deciding):

| Pages with a score in | `IT2a` dropped | `IT2a` kept | `ZL3b` dropped | `ZL3b` kept |
|---|---:|---:|---:|---:|
| ch/sh | 128 | 132 | 130 | 133 |
| o/qo | 21 | 89 | 21 | 89 |
| t/k | 0 | 90 | 0 | 92 |
| ch/sh and o/qo | 21 | 76 | 20 | 76 |
| ch/sh and t/k | 0 | 75 | 0 | 77 |
| o/qo and t/k | 0 | 86 | 0 | 86 |
| all three | 0 | 74 | 0 | 74 |

So the drop, not the size of the text, is what stops the test.

## What could be tried next

This needs a new rule fixed before it is run. It is not a reading of this one.

* Keeping shared tokens in both pairs gives 74 pages with all three scores. But then one word's
  count enters two page scores, which can make them move together by itself.
* Giving each shared token to one of its two pairs, by a seeded coin, keeps the pairs apart and
  loses no word. Its page counts and power are not known.

## Where the task or the plan was wrong

* The issue's drop of shared tokens cannot be run: it empties t/k on every page. The plan took the
  rule as written and noted from the twin lists that power might be lacking.
* The plan's "no statistic" clause decided the gate. The issue's wording gives the same result, since
  no copy can have p below .01 without a statistic.
* The page scores the task message asks to commit were never made, because the gate comes first.
* The branch is based on `runs/i1266-t1663`, not `origin/main` as the issue says, on the
  coordinator's instruction.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python
3.14 standard library, `nice -n 10`, at most 2 processes.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1675.py check` (self-test) | | 0 |
| `bash scripts/t1675_phase.sh cells DL` | ad72413d | 0, 0 |
| `bash scripts/t1675_phase.sh forecast DL` | ad72413d | 0, 0 |
| `python3.14 -B -s scripts/t1675_counts.py DL` | 2d27eb54 | 0 |
| `bash scripts/t1675_repeat.sh DL <scratch>` | this one | 0 |
| `python3.14 -B -s scripts/t1675.py control IT2a DL` (refuses, as it should) | | 1 |

The repeat made all 5 JSON files again under each of `PYTHONHASHSEED` 0 to 4. All were
byte-identical to the committed files. The `control`, `scores` and `result` phases were not run past
that refusal.

The self-test runs the planted copies, permutations and p on made-up data. Those paths never ran on
the manuscript.

There is no graph: the result is a set of counts, shown above.

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_*.json`: tokens and `V` per page and pair, and the dropped words with their counts.
* `forecast_*.json`: the failed gate.
* `counts.json`: cell counts with and without the drop.
