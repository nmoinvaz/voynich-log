# T1634 plan: does the line drift differ between rectos and versos?

Issue #1237. A new test, not a recount. T1607 found that mid-line `ch`, `o` and `t` words sit further right
than their `sh`, `qo` and `k` twins. In a bound book the gutter is at a recto's line start and a verso's
line end. This asks whether the drift differs by side. GC2a decides. IT2a is exploratory. No decoding:
positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

- T1607 and T1600: D over all paragraph lines of GC2a and ZL3b, and by Currier language and hand. No D by
  side.
- This task, before this plan: the pages by side, the line and token counts and the twin pair lists
  ([pages.md](pages.md), [pairs.md](pairs.md)). No position has been computed.

## Inputs and loader

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/IT2a-n.txt` | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |

`scripts/t1634.py` calls T1607's code (`scripts/t1600.py`) for the loader, the twin pairs, mid-line
rightwardness, D, the planted copy and its calibration. Nothing committed is edited. The loader is run page
by page, and the script stops unless the pages together equal one run over the whole file. GC2a is v101,
rendered in EVA with the T442b table. IT2a is EVA. Paragraph lines are those of T1607: `@` and `+` loci of
type P with 4 or more words left after words with `?` or `!` are dropped.

## Pages

- Side is the `r` or `v` of the folio name.
- Choice, following T741: dropped are every page named with a panel number, `fRos`, and f101r and f101v,
  which each join two panels. A single leaf that shares its sheet with a foldout stays.
- Pages with no paragraph line are dropped.
- GC2a keeps 88 rectos (1,789 lines) and 85 versos (1,615 lines).

## Twin pairs

T1607's definition: mid-line types with 30 or more tokens each. Choice: counted over the kept pages, both
sides together, so dropped pages add nothing. GC2a has 15 ch/sh, 22 o/qo and 24 t/k pairs, against
T1607's 19, 23 and 25. The same list serves both sides. As in T1607, a twin pair with a word absent from a
side, or from a bootstrap sample of it, is left out of that D.

## Statistic

D is T1607's: A minus B mean mid-line rightwardness within twin pairs, each twin pair weighted by its
tokens. It is computed for each of ch/sh, o/qo and t/k on the rectos and on the versos.

The statistic is the weighted mean over the three glyph pairs of (D on versos minus D on rectos). Choice:
"pairs" means the three glyph pairs, and the weight of each is its twin pairs' summed A plus B tokens over
the kept pages of both sides. The weights are fixed from counts and are the same in every bootstrap and
copy.

## Interval

1,000 bootstraps. Each draws the rectos with replacement, then the versos with replacement, each side to its
own page count, from `random.Random(1634)`. The same draws serve every glyph pair. Choice: central 95%, the
25th and 975th smallest of the 1,000. "Excludes 0" means the low end is above 0 or the high end below 0.

## Controls (scored first)

Copies are GC2a shuffled within each line, first and last words held, made by T1600's `copy_of`: family
words then move rightwards with probability p. p is set by T1600's bisection until mean D over 200 copies
of that side's lines equals the target.

| Arm | Planted D, rectos | Planted D, versos | Bar |
|---|---:|---:|---|
| planted | +.02 | +.05 | interval excludes 0 in 18 or more of 20 copies |
| equal | +.035 | +.035 | interval includes 0 in 18 or more of 20 copies |

- Choice: each glyph pair has the same target, so the difference of the planted arm is .03.
- Choice: the equal arm plants .035 on both sides, the midpoint of .02 and .05.
- Choice: as in T1607, one plant per glyph pair. A draw is three copies, one for each family, and each
  pair's D is read from its own copy. So the three pairs never disturb each other's plant.
- Choice: copy k of an arm, pair and side has seed `1634:{arm}:{pair}:{side}:{k}`. The calibration seeds
  are T1600's.
- Choice: the control also fails if a side cannot reach its target at p = 1.
- The number of planted intervals above 0, and of copies' intervals within .02 of 0, are reported and are
  not bars.

If either bar is missed, the verdict is **control-failed** and no D by side is computed on the real text.

A limit, known now: with one copy per glyph pair, the three pairs' errors in a copy are independent. In the
real text they come from the same lines and need not be.

## Verdict (GC2a, all kept pages)

| Condition | Verdict |
|---|---|
| a glyph pair has fewer than 5 twin pairs | undecided (choice) |
| either control bar missed | control-failed |
| the interval excludes 0 | supported (the side matters) |
| it includes 0 and lies within -.02 and +.02, ends included | refuted |
| otherwise | mixed |

Expected before running: the interval's half width will be near .02, so "refuted" needs a difference very
close to 0 and will be hard to reach.

## Reported, not deciding

- Each glyph pair's D on rectos and versos, its difference and the difference's interval.
- The same for Currier A and B and for each hand. The twin pair lists and the weights stay those of all
  kept pages. A group with a side empty, or a glyph pair with no twin pair present, shows no value.
- IT2a, same method with its own pages and lists (15, 22 and 22 pairs). It has no control of its own and
  gives no verdict.

## Commands

Python 3.14, standard library, `nice -n 10`, one process. `<dl>` is the download folder.

```
python3.14 -B -s scripts/t1634.py check
python3.14 -B -s scripts/t1634.py lists   <dl>
python3.14 -B -s scripts/t1634.py control <dl>
python3.14 -B -s scripts/t1634.py score   <dl>
python3.14 -B -s scripts/t1634_graph.py
bash scripts/t1634_repeat.sh <dl> <scratch>
```

The control is committed before `score`. `score` is run twice and compared byte for byte. `lists` and
`score` are also remade under `PYTHONHASHSEED` 0 to 4, and `control` once under another seed.
