# T1711 plan: do the three twin pairs shift together from paragraph to paragraph?

Issue #1315. A new test, not a recount. T1678 found that the paragraphs of one page lean apart in
their twin forms. T1680 found that a page's three leans show no link. A pause between paragraphs would
move every habit at once: a paragraph that leans to `sh` beyond its page would also lean to `qo` and
`k` beyond its page. No decoding: word forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1678's plan, script and report, with its mean z² per pair.
* T1680's plan, script and report, with its correlations of page scores.
* `results/t1678/score_*.json` hold a z per paragraph and pair, with shared words counted in both
  pairs. Its z values have not been read, and no report correlates them across pairs.
* No correlation of paragraph z across pairs has been computed for any file.
* No paragraph cell has been counted with shared words counted once.
* `scripts/t1711.py` has run only its self-test, on made-up data.

## Data and code

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1607/pairs.json` | twin lists | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `scripts/t1663.py` | twins, cells, redeal | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1671.py` | paragraphs, strata | `41826da362bdc7943335944f062c281fbc012782da8200cae84f7ac4720db0c9` |
| `scripts/t1675.py` | Pearson r | `6ab610b1c65a52345d71ae6b5fb527bbe1429c64e71c9f44ef2e0771975a9ad9` |
| `scripts/t1678.py` | floor of V, paragraph shift | `5b1e0938d7746074c3b2d0e34f1cdae48e82d83c7eb88811ed916d5aa5032d15` |
| `scripts/t1680.py` | shared words | `164c4793ce95832dc3f978688ee4f3de444914dfc8d59ac385cd7e78fb06b908` |
| `scripts/t1600.py` | T1607's loader | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t442_ivtff.py` | token reader | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | v101 table | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `results/t442/t442b_tables.json` | v101 to EVA | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

`scripts/t1711.py` at this commit has SHA-256
`c20d519027be29064a13c78cdce05fee6c290541547c448a16ed634e6cd85761`. It imports the scripts above and
changes no file.

## Units

* Tokens, paragraphs, pairs and strata are T1678's: a mid-line word that is a side of a T1607 twin,
  in a stratum of Currier language x pair x twin x fifth of the line x page.
* **Shared words count in one pair** (T1680's pooling, named order t/k, ch/sh, o/qo). This is a
  choice between the two earlier tasks. T1678 counted a shared word in both pairs. A token in two
  pairs moves both z the same way, even when the two glyph choices are independent. The redeal deals
  each pair apart and would not hold that link, so the test would lean to "supported".
* The form labelled 1 is `sh`, `qo` or `k`, the direction of T1607's drift. A positive r means the
  three move together that way.
* Cell: a paragraph and a pair. `O` is its count of left forms. `E` and `V` are summed over the strata
  of its tokens. `z = (O - E) / sqrt(V)`. A cell enters with `V` at least .5.
* A paragraph enters with cells for at least 2 of the 3 pairs.

## Statistic

* For each two pairs, the Pearson r of their z over the entered paragraphs that have both.
* The statistic is the mean of those r, each weighted by the tokens in both cells over its paragraphs
  (choice: this is the reading of "token-weighted").
* Two pairs that share fewer than 3 paragraphs are left out (choice).
* z is not re-centered within a page. The strata already hold each page's lean.

## Null

10,000 redeals of the labels within each stratum, so within one pair and one page. Seed 1711,
`random.Random(1711)`, one generator per file. p = (1 + redeals at or above the observed, 1e-9
slack) / 10,001, one-sided upper. The 99th percentile is the 9,900th smallest.

## Planted copies

A copy keeps every stratum's `N` and `K`, so each page keeps its own lean. Each paragraph draws:

* for each pair apart, a sign by a fair coin, times .6 log-odds. This is T1678's plant size, taken
  here as the independent spread (choice);
* one more sign, common to all three pairs, times .4 log-odds. This is the planted shared shift.

Within a stratum the left forms are redealt with each token's odds multiplied by `exp` of its
paragraph's shift, redrawn until the total is `K`. Before drawing, the stratum's mean shift is taken
from each token's shift. A factor common to a stratum does not change the law of the draw, and large
shifts would otherwise almost never hit `K`.

**Unplanted arm:** the same with a shared shift of 0. Each pair keeps its own .6 spread.

## Gates and steps, in order

1. **Counts:** `counts_<file>.json` holds the entered paragraphs, the cells, and the tokens and `V` of
   each cell. It holds no `E`, `K` or `O`. It also checks that the cells with shared words kept equal
   T1678's committed cells, and gives their paragraph counts for comparison only.
2. **Forecast,** from counts alone: 1,000 planted copies, `random.Random(17111)`. At least 970 must
   exceed the null 99th percentile. Else **control-failed**, and nothing more is run on the file. The
   forecast then adds the same 1,000 copies at shared shifts of .5, .6, .7, .8, .9, 1.0, 1.2, 1.4,
   1.6 and 2.0, and names the first that reaches 970 (choice of grid).
3. **Positive control:** 20 planted copies, `random.Random(17112)`. At least 18 must exceed the null
   99th percentile. Else **control-failed**, and the manuscript is not scored.
4. **Unplanted arm,** beside the control, not deciding: 20 copies, `random.Random(17113)`.
5. **Score.**

Seeds other than 1711 are choices. Counts and forecast are committed before any correlation of the
manuscript. `GC2a` runs the same gates. A `GC2a` miss drops only `GC2a`. An `IT2a` miss stops both.

## Decision, from `IT2a` only

1. **control-failed:** a gate missed, or no two pairs share 3 paragraphs.
2. **supported** (paragraphs shift all three pairs together): p < .01.
3. **refuted** (no shared shift as large as the plant): p > .05.
4. **mixed:** otherwise.

A bug, a hash mismatch or a difference between two runs stops the task. No bar changes after a value
is seen. There is no undecided branch.

## Reported, not deciding

* Each two pairs apart, with r and p.
* The statistic and each r for each Currier language.
* `GC2a`, the whole score.

## What the statistic cannot tell apart

* A pause from anything else that moves all three at once within a page: a paragraph's topic, its
  neighboring words, or its place on the page.
* A state that changes within a paragraph, such as line by line, is not tested apart.
* o/qo keeps only words in no other twin list, a small and special part of o/qo.
* A refuted result rules out shared shifts of the planted size, not smaller ones.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes (`IT2a` and `GC2a` side by side).

```
python3.14 -B -s scripts/t1711.py check
bash scripts/t1711_phase.sh counts   <dl>
bash scripts/t1711_phase.sh forecast <dl>
bash scripts/t1711_phase.sh control  <dl>
bash scripts/t1711_phase.sh score    <dl>
bash scripts/t1711_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`, the repeat `PYTHONHASHSEED=1`, compared with `cmp`. Nothing
in the code takes a value from set order, so the repeat is not run under five seeds.
