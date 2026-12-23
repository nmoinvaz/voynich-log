# T1678 plan: the paragraph twin lean within a page, with smaller cells

Issue #1281. A new test, not a recount. T1671 asked the same question and ended control-failed: 29
cells reached `V` of 2, and 226 of 1,000 planted copies cleared the null. No paragraph was scored.
The question is unchanged: a state set afresh at each paragraph would make the paragraphs of one page
lean differently, and a state held through the page would give them one shared lean. No decoding:
word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1671's plan, report, script and outputs: its cells at `V` of 2 (token counts and `V`), its null
  quantiles and its planted values at plus or minus .4.
* T1663's page result and T1672's recount of it. T1659's closing summary.
* No paragraph twin share, `O` or `z` has been computed for any file.
* No paragraph cell has been counted at a floor of .5.
* `scripts/t1678.py` has run only its self-test, on made-up data.

## Data and code

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1607/pairs.json` | twin lists | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `scripts/t1671.py` | paragraphs, strata, gates, score | `41826da362bdc7943335944f062c281fbc012782da8200cae84f7ac4720db0c9` |
| `scripts/t1663.py` | cells, z, null, plant | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1600.py` | T1607's loader | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t442_ivtff.py` | token reader | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | v101 table | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `results/t442/t442b_tables.json` | v101 to EVA | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

`scripts/t1678.py` imports `t1671.py` and changes no file. It sets the floor, the plant and the seeds,
and adds the unplanted arm. Its SHA-256 at this commit is
`5b1e0938d7746074c3b2d0e34f1cdae48e82d83c7eb88811ed916d5aa5032d15`.

## Units (T1671's)

* Tokens: T1607's loader (`P*` loci with locator `@` or `+`, words with `?` or `!` dropped, lines with
  4 or more words). A token is a mid-line word that is a side of a T1607 `GC2a` twin, for both files.
* Pairs: `ch`/`sh`, `o`/`qo`, `t`/`k`. A word in two lists counts once in each pair.
* Paragraph: from `<%>` to `<$>`, over every `P*` locus of a page. A mark out of order stops the script.
* The script stops unless each page's paragraphs joined equal T1663's lines, and unless its tokens
  equal T1663's.
* Stratum: Currier language x pair x twin x fifth of the line x page.
* Cell: a paragraph and a pair. `O` is its count of A forms. `E` and `V` are summed over the strata of
  its tokens: `E = sum n K / N`, `V = sum n (N-n) K (N-K) / (N² (N-1))`. `z = (O - E) / sqrt(V)`.
* **Change 1:** a cell enters with `V` at least .5, compared as exact fractions.

## Statistic and null

* The mean of `z^2` over the cells.
* 10,000 permutations of the A and B labels within each stratum, so within a page. `random.Random(1678)`,
  one generator per file. p = (1 + permutations at or above the observed) / 10,001, with a 1e-9 slack.
  The 99th percentile is the 9,900th smallest.
* `cells_<file>.json` holds each cell's token count and `V`, and counts of pages and paragraphs. It
  holds no `E`, `K` or `O`.

## Planted copies

The copy keeps every stratum's `N` and `K`, so each page keeps its own lean. Each paragraph draws one
sign by a fair coin, used for all its pairs (choice, as T1671). Within a stratum the A labels are
redealt with each token's odds of A multiplied by `exp(.6 x sign)`, redrawn until the total is `K`.

**Change 2:** .6, up from .4.

## Gates and arms, in order

1. **Forecast**, from counts alone: 1,000 planted copies (choice, as T1671), `random.Random(16781)`,
   the issue's plant seed. At least 970 must exceed the null 99th percentile. Else **control-failed**,
   and nothing more runs for that file. Cells and forecast are committed before any paragraph is scored.
2. **Positive control**: 20 planted copies, `random.Random(16782)` (choice). At least 18 must exceed
   the null 99th percentile. Else **control-failed**, and the manuscript is not scored.
3. **Unplanted null arm**, not deciding: 20 copies redealt with no plant, `random.Random(16783)`
   (choice). The count above the null 99th percentile is reported beside the control.

`GC2a` runs the same gates. A `GC2a` gate failure drops only `GC2a`. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **undecided** (choice): no `IT2a` cell has `V` of .5 or more.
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
* The pairs share words (T1672), and the null permutes each pair on its own. The pooled null spread may
  be too narrow, and the per-pair values are not independent tests.
* `V` near .5 gives `z^2` few possible values. The permutation null holds the same margins, so p stays
  valid, but one cell says little.
* The forecast and the positive control share one plant model. They do not test a second kind of
  paragraph lean.
* A refuted result rules out leans of the planted size, not smaller ones.

## Commands

Python 3.10, standard library, `nice -n 10`, one process. Windows 11, Git Bash. The worktree was made
with `git -c core.autocrlf=false worktree add`, so the hashed files are checked out as committed.

```
python -B -s scripts/t1678.py check
bash scripts/t1678_phase.sh cells    <dl>
bash scripts/t1678_phase.sh forecast <dl>
bash scripts/t1678_phase.sh control  <dl>
bash scripts/t1678_phase.sh score    <dl>
bash scripts/t1678_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`, the repeat `PYTHONHASHSEED=1`, compared with `cmp`. Choice: no
value depends on set order, so seeds 0 to 4 are not all run.
