# T1667 · Line-turn repeats against inner repeats (#1270): plan

Written before any observed repeat count of the Voynich at the turn, and before
any T1667 value. Base `004245b7` (the T1665 branch). Python 3.14, standard
library, one process at `nice -n 10`. Measure only.

## Amendment to the issue's rule

Made by the coordinator, received and recorded 2026-12-23 11:40 PST, before this
plan was pushed and before any Voynich count.

- Issue: Latin without a plant must give an interval including 1 in at least 18
  of 20 copies.
- Amended: at most 2 of 20 plain copies may have an interval above 1.
- Reason: the plain arm tests false support. T1665's own control rows, on the
  same pour, have 3 of 20 (ZL3b) and 6 of 20 (IT2a) copies with no turn repeat.
  Each gives R = 0 with the interval [0, 0], which excludes 1, so the old bar
  could not be met. A zero count now passes as no support.
- What the amended arm no longer checks: that R sits near 1. It does not guard
  the refuted branch against a test that reads low.

Nothing else in the rule changes.

## Data and loader

- `dl/ivtff/ZL3b-n.txt` and `dl/ivtff/IT2a-n.txt`. Both decide.
- T1665's loader, unchanged (`t1665_lib.lines`, departures listed in
  `results/t1665/plan.md`): paragraph lines of pages with a Currier language;
  `,`, `<->` and `<~>` split words; a token that is not plain `[a-z]+` keeps its
  place as unreadable.

## Units

- Turn pair: T1665's `turns`. Last word of line `i` and first word of `i+1`,
  same page, `i` not paragraph-end, `i+1` not paragraph-start, both readable.
- Inner pair: words at positions `j`, `j+1` of one line, neither the line's
  first nor last position, both readable.
- A repeat is two equal EVA strings.

## Nulls

- Turn: T1665's (`null_probs`). The next line's first word is re-drawn from the
  first words of the other non-paragraph-first lines of the page.
- Inner, chosen here: the second word is re-drawn from the readable inner
  positions of the page, leaving out its own position **and the first word's
  position**. The turn null never offers a word its own slot (one-word lines
  aside), so this matches it. If a page has only the pair's two inner positions,
  the pair itself is used.
- The rule says "another inner position", which can also be read to leave out
  only the second word's own position. That reading lets a word match itself,
  raises E and so raises R. It is reported beside the result and does not decide.
- E per page is the mean of 1,000 draws from the exact distribution of the
  page's sum of independent Bernoulli trials. Turn and inner each use their own
  `random.Random(1667)`, pages in loader order.

## Statistic

- `R = (O_turn / E_turn) / (O_inner / E_inner)`, sums over pages.
- Interval: 1,000 resamples of the pages that hold any pair, with replacement,
  `random.Random(16671)`; the 26th and 975th of the sorted values. A resample
  with `O_inner = 0` counts as R = infinity.

## Controls, run first, per transcription

Latin: T1665's pour of the Latin Bible into the transcription's lines. Copy `k`
of 20 starts at word `k * (len // 20)` and wraps.

- Planted: `round(0.01 T)` of the `T` turns get the next line's first word
  replaced by the last word, seed `1667-latin-{name}-{k}`. Pass: lower bound
  above 1 in at least 18 of 20.
- Plain: pass if the lower bound is above 1 in at most 2 of 20 (amended).

## Power forecast, from counts alone

- Deciding: 200 planted Latin copies (copy `c` starts at word
  `c * (len // 200)`), seed `1667-forecast-{name}-{c}`. Pass: lower bound above
  1 in at least 194 of 200 (97%).
- Reported: the share with an upper bound below 1.5 when R is 1, on the 200
  plain Latin copies and on 200 copies of the manuscript's own words with the
  pooled first words and the inner words shuffled within each page. The shuffled
  copies hold no real adjacency. They show whether "refuted" is within reach at
  the manuscript's counts.

The controls script computes, for the manuscript, only the pair and page counts.
Its output is committed before the score runs.

## Decision rule

Read in this order.

1. control-failed: any bar above fails. The manuscript is not scored.
2. supported: lower bound of R above 1 in both transcriptions.
3. refuted: upper bound of R below 1.5 in both.
4. mixed: otherwise.

An interval wholly between 1 and 1.5 reads as supported, by this order.
undecided (abstain): a transcription does not load, a bug stops the run, two
runs differ, or the manuscript has no inner repeat.

## Not deciding, only if scored

Both O/E; R with its interval on Currier A and on B pages; the literal inner
reading; every turn repeat with its loci.

## Seen before this plan

T061 found repeats between adjacent words inside Voynich lines at or above
chance (A 98 against 89.9, B 191 against 156.2), so the inner baseline is roughly
known. No turn repeat count of the manuscript has been computed by T1665 or
here. T1665's Latin turn counts are known and led to the amendment.

## Commands

    sh scripts/t1667_run.sh controls   # pair counts, control arms, forecast
    sh scripts/t1667_run.sh score      # refuses unless the gates passed

Each runs twice (`PYTHONHASHSEED` 0 and 1) and compares bytes. No value depends
on set order.

## Forecast and controls, added before the score

From `controls.json`. No observed repeat count of the manuscript is in it.

| | ZL3b | IT2a |
|---|---:|---:|
| Pages with a pair | 196 | 196 |
| Turn pairs | 3234 | 3262 |
| Inner pairs | 22220 | 21889 |
| Latin planted, lower bound above 1 (bar 18) | 20/20 | 20/20 |
| Latin plain, lower bound above 1 (bar at most 2) | 1/20 | 1/20 |
| Forecast planted, lower bound above 1 (bar 194) | 200/200 | 200/200 |
| R = 1, upper bound below 1.5: shuffled manuscript words | 73/200 | 70/200 |
| R = 1, upper bound below 1.5: plain Latin | 30/200 | 41/200 |

At the manuscript's counts, a text with R = 1 would reach "refuted" in one
transcription only about 36% of the time. A "mixed" result is therefore likely
even with no copying at the turn.
