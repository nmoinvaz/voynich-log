# T1524: T119's kept share with an interval (issue #1127)

**Call: undecided.** No language's 95% interval clears either bar. All five straddle 50%, and Latin,
German and Finnish straddle 80% too. T119's call stands.

![The five kept intervals against the 50% and 80% bars](kept.svg)

| Language | Kept | 95% interval | Last info | Against the bars |
|---|---:|---|---:|---|
| Latin | 38.1% | -28.0 to 109.8% | 1.14% | straddles 50% and 80% |
| Italian | 34.6% | 16.9 to 61.5% | 0.58% | straddles 50% |
| German | 88.2% | 41.6 to 135.4% | 0.985% | straddles 50% and 80% |
| Finnish | 38.1% | -7.4 to 95.4% | 1.02% | straddles 50% and 80% |
| Vietnamese | 34.0% | 8.8 to 58.6% | 0.80% | straddles 50% |

By the rule: 0 languages count toward sense-unit-like and 0 toward not.

## Beside T1498's 1,000 seed sets

| Language | T1498 seeds at or under 50% | Replicates at or under 50% | T1498 seeds at or over 80% | Replicates at or over 80% |
|---|---:|---:|---:|---:|
| Latin | 80.3% | 62.5% | 0.5% | 11.5% |
| Italian | 98.0% | 84.5% | 0.0% | 0.0% |
| German | 0.0% | 7.0% | 85.7% | 57.5% |
| Finnish | 74.1% | 69.5% | 1.8% | 7.0% |
| Vietnamese | 88.0% | 89.5% | 0.0% | 0.0% |

T1498's spread is the noise of the draws on fixed verses. The interval here is the noise of which
verses were taken. Using every within-line pair and many shuffles removes most of the first and
leaves the second, which is too wide to place any language.

## The plain bootstrap, which does not decide

Listing each copy of a drawn block and shuffling the copies apart gives these intervals:

| Language | Point kept | Plain 95% interval |
|---|---:|---|
| Latin | 38.1% | 91.1 to 212.1% |
| Italian | 34.6% | 66.5 to 135.1% |
| German | 88.2% | 101.2 to 190.4% |
| Finnish | 38.1% | 86.7 to 206.4% |
| Vietnamese | 34.0% | 66.6 to 131.0% |

None contains its own point estimate. Copies inflate the real mutual information and not the
shuffled one, and the across side has the fewest pairs, so it inflates most. It would put Latin,
German and Finnish at or over 80%, one short of "not sense-unit-like". The call would still be
undecided. A recount with the plain bootstrap would see these numbers.

## Checks

| Check | Result |
|---|---|
| plan.md pushed before any count on the Bibles | 09ef5ee0 |
| `checks.csv`: verse counts, T119's last info and kept, MI against `mx.mi`, pair counts | 35 of 35 pass |
| Two full runs: intervals, checks, replicates, call | byte-identical |
| Control: intervals covering a known kept of 50% or 80% (`control.csv`, one run) | 20 of 20 |
| Replicates with within excess at or under zero | 0 |

The control's pairs are independent draws with no topic drift between blocks. It shows the interval
covers on such data, not that its coverage is 95% on the Bibles.

## Unstated steps

| Step | Convention taken | Alternative and effect |
|---|---|---|
| Copies in a replicate | stay together in shuffles | shuffled apart: the table above |
| Across pair spanning two blocks | left out of replicates (26 of 3,866; Vietnamese 22 of 3,246) | not run |
| Vietnamese last block | 58 verses, drawn like a full block | not run |
| Interval | percentiles 2.5 and 97.5 | not run |
| "At or under 50%" | the whole interval | |
| Last info | unrounded | one decimal: German reads 1.0% and passes; the call is unchanged, as its interval straddles |
| Point estimate shuffles | 1,000 a side | |
| Verses, pages, letters | as T119's code | T1498 lists the alternatives |

## What this means

- T1498 recommended declaring kept unusable for a language whose interval is not wholly on one side
  of 50%. At 4,000 verses that is all five. This is beside the issue's rule, not part of it.
- The sense-unit branch could not fire whatever kept did: last info is under 1.0% in three
  languages.
- More verses would not settle the call. Verses of 3 to 15 words number 15,044 in Latin, 9,514 in
  Italian, 8,355 in German, 14,163 in Finnish and 3,358 in Vietnamese, which is already all used.
  If width falls as the square root of the verse count, only Italian might clear 50%. That is an
  estimate; no larger run was made.

## What ran

| Command | Exit |
|---|---:|
| `python3.14 -B scripts/t1524_kept.py . BIBLES results/t1524 DL` (twice) | 0 |
| `python3.14 -B scripts/t1524_control.py . BIBLES results/t1524 DL` | 0 |
| `python3.14 -B scripts/t1524_graph.py results/t1524` | 0 |

`BIBLES` is `~/Source/voynich-log/dl/bible` and `DL` its parent. One process, nice -n 10, macmini.
Latin was timed alone first, at 4 minutes.

Functions of T119 called unchanged: `t117_122.verses`, `t106_verse.verse_pages`, `mx.setup`,
`mx.lines`, `t101_104.edge_info`, and `mx.mi` and `mx.retention` for the checks. The issue text
says not to import the reviewed scripts for a recomputation. The task brief allows it for this
re-estimate.
