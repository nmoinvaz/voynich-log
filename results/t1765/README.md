# T1765: is the A and B difference in a few glyph pairs? (issue #1371)

**Verdict: control-failed** under the rule in [plan.md](plan.md). The top-10 share does not tell two
scribes from two languages. Latin and Italian are more concentrated than every pair of Nuremberg
scribes, in all 200 draws. A and B were not compared, and no C of A or B was computed.

C is the share of a comparison's JS carried by the 10 glyph pairs with the largest terms. The rule
expected two scribes to have a high C and two languages a low one.

![C of every control comparison](t1765.svg)

## Deciding values

| Check | Value | Bar | Result |
|---|---:|---:|---|
| Qualifying writers (forecast, counts only) | 6 | at least 6 | pass |
| Positive control: every writer pair's C above Latin-Italian's | 0/200 | at least 195 | **fail** |
| Negative control (not a gate): one scribe split, below every writer pair | 199/200 | at least 195 | pass |
| C_AB at least the smallest writer-pair C (supported) | not computed | at least 195 | |
| C_AB below the smallest writer-pair C (refuted) | not computed | at least 195 | |

| C at k = 10, letter forms merged | Median | 2.5% | 97.5% |
|---|---:|---:|---:|
| Latin, Italian | .414 | .401 | .426 |
| Scribes 9, 2 (highest median) | .354 | .336 | .373 |
| Scribes 1, 8 (lowest median) | .171 | .151 | .198 |
| Scribe 9 split in two | .112 | .095 | .150 |

The failure does not come from one scribe pair or from one choice:

| Positive control under | Draws passed |
|---|---:|
| Each of the 15 pairs alone | 0/200 each |
| k = 5 | 0/200 |
| k = 20 | 0/200 |
| Raw letter forms | 0/200 |

## Why it failed

Looked at after the verdict ([t1765_posthoc.py](../../scripts/t1765_posthoc.py)). It decides nothing.

Latin and Italian differ most at word ends. Seven of the ten largest terms end a word, and those
seven carry 33.6% of the JS.

| Pair (`$` is word end) | Share of JS |
|---|---:|
| `t $` | 8.3% |
| `s $` | 8.0% |
| `m $` | 6.2% |
| `o $` | 4.1% |
| `u m` | 3.3% |
| `i $` | 2.6% |
| `e $` | 2.3% |
| `a $` | 2.1% |
| `u s` | 2.1% |
| `e t` | 2.1% |

So the premise of the rule is wrong for this control. A change of language need not be spread over
many pairs.

## Groups

N is 57,633 glyph pairs. Writers 9, 1, 7, 2, 8 and 6 qualify, as in T1762
([writers.csv](writers.csv)).

## Limits

* Latin and Italian held 474 pair types a draw, the scribe pairs 645 to 725. Fewer types tend to
  raise a top-10 share, as the plan noted for A and B. How much of the gap this explains was not
  tested.
* The sampling noise of one scribe split in two has a C of .11. Scribe pairs with a small JS are
  probably pulled toward it. Not tested.
* One pair of languages, and two that are related. Another pair could concentrate less.

## Not computed

The gate failed, so none of these ran: C_AB, the top 10 pairs of A and B, herbal A against herbal B.

## Choices the issue left open

| Step | Computed | Other reading |
|---|---|---|
| "Every writer pair's C must exceed" | all 15 at once in a draw | each pair alone (also 0/200) |
| Dotless j | `ȷ` merged to `j`, which T1762 did not do | none |
| Negative control | added, not a gate | the issue names none |
| Sample behind C | the drawn pages, both halves | none |

The plan needed no correction.

## Commands

From the worktree root, Python 3.14, `DL=~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `shasum -a 256 -c SHA256SUMS` in `DL/t1762_nuremberg` (4,887 files) | 0 |
| `nice -n 10 python3.14 -B -s -P scripts/t1765_run.py counts DL results/t1765` | 0 |
| `nice -n 10 python3.14 -B -s -P scripts/t1765_run.py control DL results/t1765` | 1 (gate) |
| `nice -n 10 python3.14 -B -s -P scripts/t1765_posthoc.py DL results/t1765` | 0 |
| `bash scripts/t1765_check.sh DL <scratch>` | 0 |
| `python3.14 -B -s -P scripts/t1765_graph.py results/t1765` | 0 |

The check reruns `counts`, `control` and the post hoc script with `PYTHONHASHSEED=0` to `4`.
All 11 output files are byte-identical under all five seeds (55 of 55 `cmp`).

## Data

Nuremberg Letterbooks, books 2 to 5, [doi:10.5281/zenodo.13881575](https://doi.org/10.5281/zenodo.13881575),
CC-BY 4.0. M. Mayr et al., *Sci Data* 12, 811 (2025),
[doi:10.1038/s41597-025-05144-z](https://doi.org/10.1038/s41597-025-05144-z). No corpus text is
committed.
