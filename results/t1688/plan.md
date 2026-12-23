# T1688 plan: does the run-length page lean survive with the neighboring glyphs held fixed?

Issue #1291. A new test, not a recount. T1679 found that, with the word held fixed, each page leans to
longer or shorter `e` and `i` runs (`chedy` against `cheedy`, `dain` against `daiin`). A run's length
may also follow the next word's first glyph or the previous word's last glyph, and those carry page
vocabulary. A lean that belongs to the writer's state survives with those neighbors held fixed, as the
glyph-pair lean did in T1669. A lean that neighbor rules carry shrinks. No decoding: word forms and
their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1679's plan and report, with its `IT2a` and `GC2a` values for the run lengths without neighbor keys
  (the mean z² of 4.56 on `IT2a`, per class and per language).
* T1669's plan and script. Its results were not read.
* Nothing computed for this task from any file. `scripts/t1688.py check` has run on made-up data and
  the twin lists only.
* No run-length lean has been computed on `ZL3b`. It is a second transcription of the same manuscript
  as `IT2a`, so its lean without keys is very likely close to T1679's. It is not independent evidence
  that pages lean. The new part is what the neighbor keys do to it.

## Data

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/ZL3b-n.txt` | decides | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `dl/ivtff/IT2a-n.txt` | exploratory | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `results/t1679/t1639_pairs.md` | twin lists | `c22b414953c67770a0806f0d3918ec9fdd47e8c6539683c5f8999442ee2a315e` |
| `scripts/t1663.py` | cells, null, plant, gates | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1679.py` | twins, classes, floor, plant size | (branch `runs/i1282-t1679` at a70e273b) |

Repository files are hashed with CRLF read as LF, since this checkout is Windows. The data files hold no
CR. No solver is run. `solver/` is at 73d38a1c on origin/main.

## Units

As T1679, unchanged:

* Loader: T1663's `read_pages`, which is T1607's `t1600.load` called page by page: `P*` loci with
  locators `@` and `+`, words with `?` or `!` dropped, lines with 4 or more words. `.`, `,`, `<->` and
  `<~>` separate words. `[a:b]` reads as `a`. Both files are read as written (no rendering table).
* Page: an IVTFF page id. Foldout panels are separate pages.
* Token: a mid-line word (not first or last of its line) that is a side of a twin. `e` class: 12 twins
  (`cheedy`/`chedy` and 11 more). `i` class: 8 twins (`aiin`/`ain`, `daiin`/`dain` and 6 more).
  `aiiin`/`aiin` is left out, as in T1679. No word is in two twins.
* **Twin list, choice:** `IT2a`'s list from T1639 for both files. `IT2a` and `ZL3b` are both read as
  written, and the issue names T1679's twins. `ZL3b`'s mid-line counts of the listed words will differ
  from T1639's `IT2a` counts and are recorded, not checked. For `IT2a` the script stops unless the
  counts equal T1639's. A twin with few `ZL3b` tokens stays in.
* Fifth of the line: `5 i // (n - 1)` for word `i` (from 0) of an `n` word line.
* Stratum without keys: Currier language (`$L`, a missing value being `?`) x class x twin x fifth.
* Cell: a page and a class. `O` is the number of longer forms. `E` and `V` are the sums over the cell's
  strata of `n K / N` and `n (N - n) K (N - K) / (N^2 (N - 1))`. `z = (O - E) / sqrt(V)`. The
  statistic is the mean `z²` over cells, both classes together. A cell enters with `V` at least 1
  (T1679's floor), `V` being the one of the design in use.

## Neighbor keys (T1669's method)

* **Neighbors.** The word physically before and after the token on its line. A glyph is `@nnn;`,
  `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh` or one character. The keys are the last glyph of the previous
  word and the first glyph of the next word.
* Choice: a neighbor that the loader drops keeps its place and takes the value `dropped`. It is not
  skipped over.
* **Line edge.** The issue gives it its own value. A mid-line token has a word on both sides, so it
  cannot occur among these tokens. The script stops if it does.
* **Classes**, per file and per side, from type counts only. Choice: "type counts" is read as distinct
  word types of the loaded lines that end (previous) or begin (next) with the glyph. The 5 glyphs with
  the most types are classes of their own, ties by glyph. All else, with `dropped`, is `other`. That is
  6 classes a side. The classes, the type counts and the token counts per glyph are in
  `cells_<file>.json`, committed before any `O - E` and before the forecast.
* **Keyed stratum:** Currier language x class x twin x fifth x previous class x next class.

## The statistic without the neighbor keys, on the same tokens

Choice, as T1669:

* **Same tokens:** those whose keyed stratum holds 2 or more tokens. A token alone in its keyed
  stratum adds nothing to `O - E` or `V` with the keys. Without the keys it would count. The rule uses
  stratum sizes only, not labels.
* **Same cells:** the cells with keyed `V` of 1 or more. Both statistics have the same `O` in each
  cell. Only `E` and `V` differ.
* A keyed stratum with 2 or more tokens, all of one form, stays in. Without keys its tokens can move
  `O - E`, and that is what the neighbors carry.

## Null, forecast, controls

* **Null:** 10,000 permutations of the form labels within strata across pages, `random.Random(1688)`,
  one generator per file and design. p = (1 + permutations at or above the observed) / 10,001, with a
  1e-9 slack. The 99th percentile is the 9,900th smallest. The statistic without keys gets its own
  permutations within its own strata.
* **Forecast** (gate 1), from counts alone, committed before any page is scored: 1,000 planted copies,
  `random.Random(16881)`. A plant is T1663's with a shift of .6: each page draws one sign by a fair
  coin, used for both classes. Within a keyed stratum the labels are redealt with each token's odds of
  the longer form multiplied by `exp(.6 x sign)`, redrawn until the total is `K`. The keyed margins are
  kept. At least 970 (97%) must exceed the keyed null 99th percentile. Else **control-failed**, and
  nothing more is run for that file.
* **Positive control** (gate 2), scored first: 20 planted copies, `random.Random(16882)`. At least 18
  must exceed the same percentile. Else **control-failed**, and the manuscript is not scored.
* **Unplanted null arm**, beside the control, not deciding: 20 redeals within the keyed strata,
  `random.Random(16883)`. The count above the percentile is reported.
* A `ZL3b` gate failure stops both files. An `IT2a` failure drops `IT2a` only.
* The control draws from the forecast's generator family and checks the code on new draws and little
  else. There is no other negative arm: the permutation null is the unplanted distribution.

## Decision, from `ZL3b` only

`x` is the mean `z²` minus 1 with the keys, over all cells of both classes. `x0` is the same without
them, on the same tokens and cells. `p` is of the keyed statistic, and `p0` of the one without keys.

1. **control-failed**: a `ZL3b` gate missed.
2. **undecided**: `x0` is zero or less, or `p0` is above .05 (choice). There is then no lean on these
   tokens to keep or lose. If `p` is also above .05, the issue's rule would call this refuted, and the
   report says so as the other reading.
3. **refuted**: `p` > .05, or `x` < .25 `x0`.
4. **supported** (the lean survives its neighbors): `p` < .01 and `x` >= .5 `x0`.
5. **mixed**: otherwise.

The bars are the issue's and do not change after a value is seen.

## Dilution

The excess of a given lean grows with `V`, and finer strata give less `V`. So `x` can fall below `x0`
even if the neighbors carry nothing. Two counts show the size of this, both committed before any page
is scored:

* `V` summed over the cells with and without keys (`cells_<file>.json`).
* A **calibration** (choice, not deciding, as T1669): 200 copies, `random.Random(16884)`, with the plant
  made in the strata without keys, so the neighbors play no part. Each copy is scored both ways. It
  gives the `x / x0` that such a lean would show (`calibration_<file>.json`).

If the calibration's ratio is under .5, a lean that owes nothing to the neighbors would not be expected
to reach "supported". The report then says so next to the verdict.

## Reported, not deciding

* `x`, `x0`, their ratio, `p` and `p0` for `e` and `i` apart, for each Currier language, and for each
  class within each language, from the same permutations.
* The same with each neighbor key alone (`previous only`, `next only`), each with its own cells and
  tokens by the rules above.
* **Neighbors alone:** the statistic without keys on 10,000 redeals within the keyed strata, the
  value the keyed margins give with no page lean.
* T1679's own statistic (all mid-line twin tokens, floor of 1) on `ZL3b` and on `IT2a`. On `ZL3b` it is
  the first run-length score there.
* `IT2a`, the whole score.

## What the statistic cannot tell apart

* Holding one glyph on each side does not hold the whole neighbor word, or words farther off. A lean
  that survives can still be page vocabulary acting through those.
* Glyphs in `other` are not held apart.
* A scribe's habit from a transcriber's: run lengths are stroke counts read by eye. Two transcriptions
  of the same ink do not rule that out.
* A lean that lasts a page from one that lasts a few lines.
* A state through a sitting from any other page property, such as section, hand or layout.
* `ZL3b` and `IT2a` read the same ink, so the second is no replication of the first.

## Commands and reproducibility

Python 3.10, standard library, one process at below-normal priority (set in the script).

```
py -3.10 -B -s scripts/t1688.py check
bash scripts/t1688_phase.sh cells    <dl>
bash scripts/t1688_phase.sh forecast <dl>
bash scripts/t1688_phase.sh control  <dl>
bash scripts/t1688_phase.sh score    <dl>
bash scripts/t1688_repeat.sh <dl> <scratch>
```

Each of cells, forecast, control and score is committed before the next runs. Then all are made again
under `PYTHONHASHSEED` 0 to 4 into `<scratch>` and compared with `cmp`. A bug, a hash mismatch or a
difference between two runs stops the task.
