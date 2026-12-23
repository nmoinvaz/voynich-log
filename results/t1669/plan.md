# T1669 plan: does each page's twin lean survive with the neighboring glyphs held fixed?

Issue #1272. A new test, not a recount. T1663 found that, with the word held fixed, each page leans to
one twin form. The choice between twins also follows the neighboring words (the sh-then-q link, T619
and T1652), and those are page vocabulary. A lean that a scribe carries through a sitting survives
with the neighbors held. A lean that neighbor rules carry into the choice shrinks. No decoding: word
forms and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1663's plan and report, with its `IT2a` and `GC2a` values, including per-pair and per-language ones.
* T1607's committed twin lists, with their pooled mid-line token counts.
* Nothing computed for this task from any file. `scripts/t1669.py check` has run on made-up data only.
* No page lean has been computed on `ZL3b`. It is a second transcription of the same manuscript as
  `IT2a`, so its lean without the neighbor keys is very likely close to T1663's. It is not independent
  evidence that pages lean. The new part is what the neighbor keys do to it.

## Data

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/ZL3b-n.txt` | decides | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `dl/ivtff/IT2a-n.txt` | exploratory | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t1607/pairs.json` | twin lists | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `scripts/t1663.py` | cells, null, plant, gates | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1600.py` | T1607's loader | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |
| `scripts/t442_ivtff.py` | token reader | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |

## Units

As T1663, unchanged:

* Loader `t1600.load`: `P*` loci with locators `@` and `+`, words with `?` or `!` dropped, lines with 4
  or more kept words, called once per page. `.`, `,`, `<->` and `<~>` separate words. `[a:b]` reads
  as `a`.
* Token: a mid-line word that is a side of a twin in T1607's `GC2a` lists (19 ch/sh, 23 o/qo, 25
  t/k). A word in two lists counts once in each pair.
* Cell: a page and a pair. `O`, `E`, `V`, `z` as T1663. A cell enters with `V` at least 2. The
  statistic is the mean of `z^2` over the cells.

New:

* **Neighbors.** The word physically before and after the token on its line. A glyph is
  `@nnn;`, `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh` or one character (T1607's). The keys are the last
  glyph of the previous word and the first glyph of the next word.
* Choice: a neighbor that the loader drops keeps its place and takes the value `dropped`. It is not
  skipped over.
* **Line edge.** The issue gives it its own value. A mid-line token has a word on both sides, so the
  value cannot occur among T1663's tokens. The script stops if it does.
* **Classes**, per file and per side. Choice: "type counts" is read as distinct word types of the
  loaded lines that end (previous) or begin (next) with the glyph. The 5 glyphs with the most types
  are classes of their own, ties by glyph. All else, with `dropped`, is `other`. 6 classes a side. No
  page or label enters.
* **Keyed stratum:** Currier language x pair x twin x fifth x previous class x next class.

## The statistic without the neighbor keys, on the same tokens

Choice:

* **Same tokens:** those whose keyed stratum holds 2 or more tokens. A token alone in its stratum adds
  nothing to `O - E` or `V` with the keys, so dropping it leaves the keyed statistic unchanged. Without
  the keys it would count. The rule uses stratum sizes only, not labels.
* **Same cells:** the cells with keyed `V` of 2 or more. Both statistics have the same `O` in each
  cell. Only `E` and `V` differ.
* A stratum with 2 or more tokens, all of one form, stays in. Without the keys its tokens can move
  `O - E`, and that is what the neighbors carry.

## Statistic, null, gates

* **Null:** 10,000 permutations of the labels within keyed strata, `random.Random(1669)`, one
  generator per file and design. p and the 99th percentile as T1663. The statistic without keys gets
  its own permutations within its own strata.
* **Forecast** (gate 1), from counts alone: 1,000 copies with T1663's plant (one sign per page, plus or
  minus .4 log-odds, keyed strata margins kept), `random.Random(16691)`. At least 970 must exceed the
  null 99th percentile. Else **control-failed**, and nothing more is run for that file.
* **Positive control** (gate 2): 20 copies, `random.Random(16692)`. At least 18 must exceed it. Else
  **control-failed**, and the manuscript is not scored.
* A `ZL3b` gate failure stops both files. An `IT2a` failure drops `IT2a` only.
* The control draws from the forecast's generator. It checks the code on new draws and little else.
  There is no negative arm: the permutation null is the unplanted distribution.

## Decision, from `ZL3b` only

`x` is the mean `z^2` minus 1 with the neighbor keys, `x0` the same without them, both over all pairs.
p is of the keyed statistic.

1. **control-failed**: a `ZL3b` gate missed.
2. **undecided**: `x0` is zero or less, so there is no lean to keep.
3. **refuted**: p > .05, or `x < .25 x0`.
4. **supported**: p < .01 and `x >= .5 x0`.
5. **mixed**: otherwise.

## The bar and dilution

The excess of a given lean grows with `V`, and finer strata give less `V`. So `x` can fall below `x0`
even if the neighbors carry nothing. The bars are the issue's and stay. Two counts show the size of
this effect, both committed before any page is scored:

* `V` summed over the cells with and without keys (`cells_<file>.json`).
* A **calibration** (choice, added here, not deciding): 200 copies, `random.Random(16693)`, with the
  plant made in the strata without keys, so the neighbors play no part. Each copy is scored both ways.
  It gives the `x / x0` that such a lean would show (`calibration_<file>.json`). The copies keep the
  real margins of the strata without keys, not the keyed ones.

If the calibration's ratio is under .5, a lean that owes nothing to the neighbors would not be expected
to reach "supported". The report then says so next to the verdict.

## Reported, not deciding

* `x`, `x0`, their ratio and p per pair and per Currier language.
* The same with each neighbor key alone, each with its own cells and tokens by the rules above.
* **Neighbors alone:** the statistic without keys on 10,000 redeals within the keyed strata. It is what
  the keyed margins give with no page lean.
* T1663's own statistic (all mid-line twin tokens, its cells) on `ZL3b` and `IT2a`.
* `IT2a`, the whole score.

## What the statistic cannot tell apart

* Holding one glyph on each side does not hold the whole neighbor word, or words farther off. A lean
  that survives can still be page vocabulary acting through those.
* Glyphs in `other` are not held apart.
* A lean that lasts a page from one that lasts a few lines.
* A state through a sitting from any other page property, such as section, hand or paragraph layout.
* The pairs share words, and the null permutes each pair on its own (T1663's limit).

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes, one per file.

```
python3.14 -B -s scripts/t1669.py check
bash scripts/t1669_phase.sh cells    <dl>
bash scripts/t1669_phase.sh forecast <dl>
bash scripts/t1669_phase.sh control  <dl>
bash scripts/t1669_phase.sh score    <dl>
bash scripts/t1669_repeat.sh <dl> <scratch>
```

Each phase is committed before the next runs. Then all are made again under `PYTHONHASHSEED` 0 to 4
into `<scratch>` and compared with `cmp`. A bug, a hash mismatch or a difference between two runs
stops the task. No bar changes after a value is seen.
