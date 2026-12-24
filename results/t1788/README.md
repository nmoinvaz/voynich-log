# T1788: a period scribe's spelling under the Voynich's merge (issue #1394)

**Verdict: refuted.** In the Nuremberg Letterbooks as written, the merge weakens the link between
neighbor words for all three writers: median G .69, .74 and .70, against the refutation bar of
1.003. All 15 runs fall between .68 and .76. The same test reads G 1.58 to 2.20 once 3 spellings per
word are planted at word edges, so it could have seen a gain.

![G per run, as written and with planted spellings](t1788.svg)

## Deciding values

| Check | Writer 9 | Writer 1 | Writer 7 | Bar | Result |
|---|---:|---:|---:|---|---|
| Positive control: edge plant, runs at G 1.5 or more | 5/5 | 5/5 | 5/5 | at least 4 of 5 | pass |
| Positive control: G, lowest to highest run | 1.58 to 1.71 | 2.01 to 2.20 | 1.82 to 2.19 | | |
| Negative control: interior plant, median G | 0.693 | 0.751 | 0.677 | below 1.30 | pass |
| As written, median G | 0.687 | 0.740 | 0.704 | supported: 2 writers at 1.30 or more; refuted: all 3 at 1.003 or less | **refuted** |

## Beside, not deciding

| Median G | Writer 9 | Writer 1 | Writer 7 |
|---|---:|---:|---:|
| Folded, written lines (deciding) | 0.687 | 0.740 | 0.704 |
| As written, not folded | 0.713 | 0.742 | 0.733 |
| 9-word chunks | 0.695 | 0.752 | 0.707 |
| Shuffle seeds 1789 to 1792, range | 0.687 to 0.692 | 0.743 to 0.748 | 0.699 to 0.704 |

All writers pooled, 38 runs: median G 0.717.

| Median of 5 runs, 11,000 tokens each | Writer 9 | Writer 1 | Writer 7 |
|---|---:|---:|---:|
| Link before, bits | 1.14 | 0.92 | 0.81 |
| Link after, bits | 0.79 | 0.69 | 0.56 |
| Types before | 1583 | 1940 | 1884 |
| Types after | 1169 | 1468 | 1405 |
| Types removed (median of the runs' shares) | 26.6% | 23.8% | 25.4% |
| One-off types before | 49.8% | 53.3% | 51.6% |
| One-off types after | 49.3% | 50.6% | 50.2% |

Every run is in `score.md`, and every planted run in `gate.md`.

## What this says

* The merge removes 24 to 27% of these writers' types. T1776 found it removes 63% (A) and 60% (B)
  of IT2a's.
* The writers' own spelling does not do what the planted 3 spellings per word do. The period
  spelling in these letter books does not produce the Voynich's G of 1.64 to 1.93.
* It does not rule out every spelling habit. The plant is a free, even choice among 3 spellings at
  word edges. The German Bible forecast put 2 spellings per word at G .99 to 1.31, so weaker
  variation would not have reached 1.30. A choice that follows the neighbor word was not planted.
* The text is one city chancery's formulaic letters. Spelling here includes abbreviation: the
  loader drops the editors' expansions, so an abbreviated form counts as its own spelling.

## The plan

Nothing in it had to change. The negative control is an addition to the issue's rule. It could only
have taken "supported" away, and it passed.

One line of the issue disagrees with the ledger. Its hypothesis says the merge lowers the link in all
77 Bibles. `results/t1776/score.json` has 6 of the 77 above 1, the highest 1.064 (Zulu-NT). The 95th
percentile of 1.003 is right, and no bar here depends on the sentence.

## Commands

Run from the worktree root. Each step runs under `PYTHONHASHSEED` 0 and 1 and compares its JSON and
Markdown byte for byte. No sum runs in set order, so no wider seed spread was run.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1788_selftest.py` (made-up text) | 0 |
| `scripts/t1788_run.sh gate`: corpus hashes, two runs, `cmp` | 0 |
| `scripts/t1788_run.sh score`: corpus hashes, two runs, `cmp` | 0 |
| `python3.14 -B -s scripts/t1788_graph.py` | 0 |

All ran at `nice -n 10`, one process. Order: plan and scripts `bce3b86a`, gate `11b602bc`, then the
score.
