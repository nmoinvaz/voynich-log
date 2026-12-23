# T1671 plan: does the twin lean change from paragraph to paragraph within a page?

Issue #1274. A new test, not a recount. T1663 found that each page leans to one twin form with the
word held fixed. A state set afresh at each paragraph would make the paragraphs of one page lean
differently. A state held through the sitting would give them one shared lean. No decoding: word
forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1663's plan, report and script, including its page-level result (mean z² 3.54 in `IT2a`).
* T1659's plan, and T1642's paragraph reader. T1607's twin lists.
* The number of `<%>` and `<$>` marks in `IT2a` and `GC2a`.
* No paragraph twin count, `V`, share or `z` has been computed for any file.
* `scripts/t1671.py` has run only its self-test, on made-up data.

## Data and code

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1607/pairs.json` | twin lists | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `scripts/t1663.py` | cells, z, null, plant | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1600.py` | T1607's loader | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t442_ivtff.py` | token reader | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | v101 table | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `results/t442/t442b_tables.json` | v101 to EVA | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

`scripts/t1671.py` wraps `t1663.py` and changes none of it. Its SHA-256 at this commit is
`41826da362bdc7943335944f062c281fbc012782da8200cae84f7ac4720db0c9`.

## Units

* Tokens, twins and loader are T1663's: T1607's loader (`P*` loci with locator `@` or `+`, words with
  `?` or `!` dropped, lines with 4 or more words), mid-line words that are a side of a T1607 `GC2a`
  twin, for both files. A word in two lists counts once in each pair.
* Paragraph. Choice: from `<%>` to `<$>`, over every `P*` locus of a page, as T1642 and T1659 read it.
  So a `*P` or `=P` line can open or close a paragraph, though its words are not counted. A mark out of
  order stops the script.
* The loader is called once per paragraph. The script stops unless each page's paragraphs joined
  equal T1663's lines for that page, and unless its tokens (page, pair, stratum, label) equal
  T1663's.
* Stratum: Currier language x pair x twin x fifth of the line x **page**.
* Cell: a paragraph and a pair. `O`, `E`, `V` and `z` as T1663, over the strata of the cell's tokens. A
  cell enters with `V` at least 2, compared as exact fractions.
* "Pages with at least 2 paragraphs" needs no filter. On a page whose tokens sit in one paragraph
  every stratum has `V = 0`, so no cell can enter. The counts of such pages are reported.

## Statistic and null

* The mean of `z^2` over the cells.
* 10,000 permutations of the A and B labels within each stratum, so within a page, `random.Random(1671)`,
  one generator per file. p = (1 + permutations at or above the observed) / 10,001, with a 1e-9 slack.
  The 99th percentile is the 9,900th smallest.
* `cells_<file>.json` holds each cell's token count and `V`, and counts of pages and paragraphs. It
  holds no `E`, `K` or `O`. It is committed before any paragraph is scored.

## Planted copies

The copy keeps every stratum's `N` and `K`, so each page keeps its own lean. Each paragraph draws one
sign by a fair coin, used for all its pairs. Within a stratum the A labels are redealt with each
token's odds of A multiplied by `exp(.4 x sign)`, redrawn until the total is `K` (T1663's `planted`,
with the paragraph as the unit). Choice: the issue says "random sign per paragraph", read as one sign
per paragraph, not one per cell. Paragraphs of a page that draw the same sign differ in nothing
after the margins are kept; no sign is forced to differ.

## Gates, in order

1. **Forecast**, from counts alone: 1,000 planted copies (choice, as T1663), `random.Random(16711)`.
   At least 970 must exceed the null 99th percentile. Else **control-failed**, and nothing more runs
   for that file.
2. **Positive control**: 20 planted copies, `random.Random(16712)` (choice). At least 18 must exceed
   the null 99th percentile. Else **control-failed**, and the manuscript is not scored.

The positive control draws from the forecast's generator. It tests the scoring code on new draws, not
a second model of a paragraph lean. There is no negative arm: the issue fixes one arm, and the
permutation null is the unplanted case.

`GC2a` runs the same two gates. A `GC2a` gate failure drops only `GC2a`. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **undecided** (choice): no `IT2a` cell has `V` of 2 or more.
3. **supported** (each paragraph has its own lean): p < .01.
4. **refuted** (the page's paragraphs share one lean): p > .05.
5. **mixed**: otherwise.

A bug, a hash mismatch or a difference between two runs stops the task. No bar changes after a value
is seen.

## Reported, not deciding

* The statistic and p for each pair, each Currier language, first paragraphs and later ones, from the
  same permutations. "First" is the first paragraph on the page in file order.
* `GC2a`, the whole score.

## What the statistic cannot tell apart

* A lean that lasts a paragraph from one that lasts a few lines.
* A paragraph's own state from its vocabulary acting through neighbor words, which the null does not
  hold.
* A paragraph state from the habits of a paragraph's first line, which is not held apart.
* The pairs share words, and the null permutes each pair on its own. The pooled null spread may be too
  narrow. The per-pair values are free of this.
* A refuted result rules out leans of the planted size, not smaller ones.

## Commands

Python 3.10, standard library, `nice -n 10`, one process. Windows 11, Git Bash. The worktree was made
with `git -c core.autocrlf=false worktree add`, so the hashed files are checked out as committed.

```
python -B -s scripts/t1671.py check
bash scripts/t1671_phase.sh cells    <dl>
bash scripts/t1671_phase.sh forecast <dl>
bash scripts/t1671_phase.sh control  <dl>
bash scripts/t1671_phase.sh score    <dl>
bash scripts/t1671_repeat.sh <dl> <scratch>
```

Cells, forecast, control and score are each committed before the next runs. The first run uses
`PYTHONHASHSEED=0`, the repeat `PYTHONHASHSEED=1`, compared with `cmp`. Choice: no value depends on
set order, so seeds 0 to 4 are not all run.
