# T890 · Do p and f words on a paragraph's first line sit together?

[Issue 493](https://github.com/nmoinvaz/voynich-log/issues/493). The rule is the issue's, copied here.
This file and the gate results are committed before any position after the opener is read.

## Lines and words

* Loci of type `P` opening with `<%>`, folio pages only (the T442 page pattern, so fRos is out).
* ZL3b-n.txt and IT2a-n.txt, scored apart.
* Words split at `.`, `,`, `<->` and `<~>`.
* Slots are words 2 to n. The opener is dropped. Lines with fewer than 3 slots are dropped.
* A word is marked if it contains `p` or `f`, so `cph` and `cfh` count.
* A line with no marked word adds nothing to the statistic, the fit or the null.

## Statistic and null

* Statistic `A`: adjacent slot pairs with both words marked, summed over lines.
* Each line keeps its slot count and marked count.
* A placement's chance is proportional to the product of its places' weights.
* A place takes the weight of its fifth of the line, `int((i + .5) * 5 / n)`.
* The five weights are fitted on the same transcription's first lines, so that the expected marked
  count in each fifth equals the observed one.
* The per-line pair distributions are convolved exactly. `p` is the upper tail at `A`.
* `O/E` is `A / E`. The upper bound is `(A + 1.645 sd) / E`.

## Verdict

| Word | Condition |
|---|---|
| supported | `O/E >= 1.15` and `p <= .01` in both, and the t-word excess under half the p/f excess in both |
| explained-by-control | the first part passes, and the t-word excess is at least half in either |
| refuted | upper bound of `O/E < 1.12` in both |
| undecided | otherwise |
| control-failed | the gate fails |

t words contain `t` and neither `p` nor `f`. They use the same method with their own fit.

## Gate

200 synthetic books per case, from the real margins of both transcriptions. Seed
`Random(f'890:{case}')`. Each book goes through the whole verdict rule.

| Case | Position profile | p/f lines paired | t lines paired | Pass |
|---|---|---|---|---|
| flat null | 1 1 1 1 1 | 0 | 0 | supported at most 10 |
| position null | .6 1 1.2 1.6 .6 | 0 | 0 | supported at most 10 |
| p/f pairing | .6 1 1.2 1.6 .6 | 40% | 0 | supported at least 160 |
| p/f and t pairing | .6 1 1.2 1.6 .6 | 40% | 40% | explained-by-control at least 160 |

The plant picks each line with 2 or more marked words with chance .4 and gives two of them
adjacent places.

Two limits of the synthetic books, fixed here:

* The two transcriptions and the two marks are drawn independently. Real transcriptions are near
  copies, so the gate also reports how often each transcription alone passes the first part.
* p/f and t places are drawn without excluding each other.

## Beside, no verdict

* Commas joined: `,` removed instead of splitting.
* k words (contain `k`, no `p` or `f`), same method.
* p/f pairs by the separator between the two words: space, comma, drawing gap.
* The fitted position profile and the observed marked share by fifth.

## Already known

`scripts/t890_pilot.py` used margins and synthetic books only. Its results are in the issue.
Outside this repo, Neal and Pelling report p/f words adjacent about twice as often as a raw rate.

## Order

    t890_run.py IVTFF_DIR results/t890 gate     (commit)
    t890_run.py IVTFF_DIR results/t890 score
