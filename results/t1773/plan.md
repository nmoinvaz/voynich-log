# T1773 plan: T1771 rerun with a planted .6

Issue #1379. A new test, not a recount. Written before any T1773 value was computed.

## What had been seen

This is T1771 (#1377) with a larger planted size and a new seed, so much is already public:

* T1771's forecast from counts alone: 710 of 1,000 at a planted log odds ratio of .4, then 840, 910,
  953 and **980 at .60** (`results/t1771/needed.tsv`, seed 1771). The issue's .6 comes from that
  table, so the power gate here is close to known;
* T1771's size check (10 of 1,000), counts, loader tallies and positive reference (inside words, log
  odds ratio 1.41, p .0001). The data are the same, so the reference here is not new evidence; only
  its permutations change;
* T1766's pooled dotted and dotless counts by the previous word's last letter, which show more
  dotting after `m`, `n` and `u` than after `a`.

The minim-against-other value across the space, with the word held, has never been computed.

## Method

Everything is `results/t1771/plan.md`: data, loader, units, minim class (`m n u i ı`), word x writer
x book strata, Mantel-Haenszel log odds ratio, two-sided p from 10,000 permutations within strata,
copies with the margins kept, and its choices where the T1771 issue was open. The corpus is
`~/Source/voynich-log/dl/t1762_nuremberg`; `shasum -a 256 -c SHA256SUMS` passed. No script calls the
solver (solver commit 73d38a1c).

`scripts/t1773_run.py` runs T1771's code unchanged except:

| | T1771 | T1773 |
|---|---|---|
| seed of permutations and copies | 1771 | 1773 |
| planted log odds ratio | .4 | .6 |
| output folder | `results/t1771` | `results/t1773` |

## Order and gates

Each step is committed and pushed before the next.

1. **Self-test** (`t1773_selftest.py`) on made-up data, including the score path.
2. **Counts.** `counts.tsv` and `loader.tsv` must be byte-identical to T1771's, which includes the
   unit digests. Else the loader or corpus changed: stop.
3. **Positive control**, inside words. p must be below .001.
4. **Size check.** 1,000 copies with no effect. At most 20 may give p below .01.
5. **Power forecast**, from margins only. 1,000 copies with a planted log odds ratio of .6. At least
   970 must give p below .01.
6. **Score** the first-letter units, only if 2 to 5 pass.

The negative control is the size check.

Odds of the gates, before running: the size bar fails by chance about .15% of the time at a true rate
of .01. If the true power is near T1771's .98, the forecast passes with probability about .99; at
.975, about .87.

## Decision

On the first-letter p, as the issue has it:

| p | verdict |
|---|---|
| below .01 | supported |
| above .05 | refuted |
| otherwise | mixed |

Control-failed if step 3, 4 or 5 fails, or a test is undefined; the manuscript is then not scored.
Undecided if the checksum or step 2 fails, or two full runs are not byte-identical.

The sign does not enter the rule. A p below .01 with a negative log odds ratio is reported as
supported under the rule and against the hypothesis' direction.

### What "supported" can and cannot say

The issue glosses supported as "the habit crosses the space at 43% or more of its inside strength".
p below .01 does not show that. It shows a link different from none: T1771's permutations reached
p .01 at a |log odds ratio| of about .33, which is 23% of the inside 1.41. The verdict follows the
issue's rule. The size is read from the observed log odds ratio beside .6, which does not decide,
and the README will say which of the two readings it supports.

Refuted is sound as glossed: an effect of .6 would reach p below .01 in about 98% of copies, so a p
above .05 is strong evidence against one that large.

The inside-word reference compares positions within a word, and rests on 644 units. It does not
show power across the space; the forecast does.

## Not deciding

T1771's list: the log odds ratio beside the inside-word one; each writer; the previous letter in
full; first-letter units after a previous word with no expan; the inside reference without
word-final letters.

## Determinism

No set is iterated, so no value depends on set order. Scripts run with
`nice -n 10 python3.14 -I -B`, one process at a time. `-I` ignores `PYTHONHASHSEED`, so each run has
a random hash seed. A second full run into a scratch folder is compared byte for byte.
