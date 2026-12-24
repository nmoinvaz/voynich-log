# T1601 plan: do the generators reproduce the mid-line glyph drifts?

Issue #1204. A new test, not a recount. T1607 found that in GC2a, away from the first and last word of a
line, `ch`, `o` and `t` words sit further right than their `sh`, `qo` and `k` twins. This asks whether
text made without the manuscript shows the same. No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

- GC2a, from T1607: D = +0.0567 (ch/sh), +0.0343 (o/qo), +0.0395 (t/k), and its null 99th percentiles.
  All three pairs passed there, so all three are tested.
- ZL3b, from T1600: the three D that size the plants, +0.0542, +0.0335, +0.0389.
- The texts below: line, word and type counts and SHA-256, in [texts.md](texts.md). No twin pair list,
  position, D, null or interval has been computed for any of them.

## Code

`scripts/t1601.py` imports `scripts/t1607.py`, which imports `scripts/t1600.py`. Neither is edited. The
loader rule (a line needs 4 words), the twin pair rule (mid-line types with 30 or more tokens each),
rightwardness, D, the length-stratified difference, the null (1,000 within-line shuffles,
`random.Random(1600)`), the three-part pass rule, the plant and its bisection are T1600's functions,
called as they are. GC2a is read by T1600's loader. The other texts go to the same functions as lines of
words.

## Sources

| Text | Source | SHA-256 |
|---|---|---|
| GC2a | `dl/ivtff/GC2a-n.txt`, loader and tables as in T1607 | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| Naibbe (T068) | `voynich-research` commit 816e49d, `voynich_20261028/controls/generated/naibbe_ciphertext.txt` | `0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60` |
| Timm (T686) | T458's port `scripts/t458_selfcite.py`, seeds 19, 1, 2, 3, 1,200 lines each | each run equals the SHA-256 in `results/t686/check.json` |
| Timm glyph tables | `dl/timm_gen/repo/.../voynich/text/Glyph.java` | `130222af0e736a79dbfa507b24d0a2d182169ece6899ea64ac9147fc11c5169e` |
| Gaskell and Bowern (T458) | `dl/gaskell/repo/data/gibberish_transcriptions.zip`, the 38 `Gibberish - ` files | `a4bfa58af956603ab6607227ad640e01cb695c7b492c6914488bd30f6d0aebbe` |
| Junction model 3 (T213) | **not available** | - |

Junction model 3: the assignment allows it only if T213's report names its script and seed.
`results/t213.md` names neither. `tasks.csv` and `README.md` name `scripts/t213_model3.py`, and its seeds
are defaults in the code, so a later task could score it. It is not generated here.

The Timm port imports `numpy` for one type, a 32-bit float. This run is standard library only, so
`t1601.py` supplies that type itself. All four runs match T686's hashes byte for byte.

## Cuts

The template is GC2a's paragraph lines under T1607's loader: 3,840 lines, their word counts in order.
"Lines" and "words" are after the 4-word rule. The SHA-256 of each cut text is in [texts.md](texts.md).

| Text | Cut | Lines | Words | Own line edges |
|---|---|---:|---:|---|
| Naibbe | poured: the word stream fills the template's lines in order | 3,825 | 34,802 | no |
| Timm | own lines: the first 3,840 lines of 4 or more words, line *i* cut to its first *n_i* words | 3,840 | 30,597 | starts yes; an end only where the line was not cut |
| Gaskell | as written: each file's lines, files in name order, pooled into one text | 1,373 | 9,473 | yes |

- Choice, Naibbe: the file's 1,063 lines average 33 words and are not manuscript lines, so the stream is
  poured. It is 162 words short of the template, so the last 15 template lines are left out.
- Choice, Timm: the generator writes lines and has rules for them, so its own lines are used. A line with
  fewer words than *n_i* stays short.
- Choice, Gaskell: the issue says lines as given, so there is no cut. A word is lowercased and stripped of
  everything but letters. Accented letters are kept. One sample is too small for 30-token twins, so the 38
  are pooled.

Reported, not deciding: the Timm text **uncut** (the same 3,840 lines, whole) and **poured** (its whole
word stream into the template).

## GC2a's interval

1,000 resamples of GC2a's 3,840 lines with replacement, `random.Random(1601)`, one set of resamples for
the three pairs. The twin pair lists are T1607's, held fixed. The 95% interval runs from the 25th to the
975th smallest D. D itself must equal T1607's.

## A text reproduces a pair

Both, with the text's own twin list and its own null:

1. it passes T1600's bar: D above the text's null 99th percentile, the length-stratified difference above
   0, and at least 2/3 of its twin pairs in the stated direction;
2. D is above 0 and inside GC2a's 95% interval, ends included.

## Controls, run first

For each glyph pair, on the cut Timm text.

- Plant: T1600's `calibrate` and `copy_of`, with the target T1607 used, the full ZL3b D. Choice: 20
  planted and 20 unplanted within-line shuffled copies, seed strings as in T1600. The issue says "a
  copy"; 20 copies with a bar follow T1607.
- Positive: at least 18 of 20 planted copies **reproduce** the pair.
- Negative: at most 1 of 20 unplanted copies passes T1600's bar. The interval is left out of this count,
  since it would hide a false pass.
- A pair that misses either bar, or has fewer than 5 Timm twin pairs, is `control-failed`. No text is
  scored for it. If all three fail, nothing is scored.

The control is committed before `score`.

## Outcome for one text and one pair

| Outcome | When |
|---|---|
| untestable | the text has fewer than 5 twin pairs |
| reproduces | both conditions above |
| no power | does not reproduce, and the Voynich-sized target is under 1.5 times the text's null q99 (T1607's power rule) |
| does not | the rest |

## Verdict

The hypothesis is that the drift separates the Voynich from these texts. Choice throughout:

| Condition, checked in order | Verdict |
|---|---|
| any deciding text reproduces any pair that passed its control | refuted (does not separate) |
| any pair is control-failed | control-failed |
| Naibbe and Timm both `does not` on all three pairs | supported (separates) |
| otherwise | undecided |

- Gaskell may be `untestable` or `no power` without blocking `supported`. Its twins are Latin-letter
  strings and may not reach 30 tokens. A `supported` verdict then does not cover human gibberish, and the
  README says so. Junction model 3 is not covered either.
- `mixed` is not an outcome of this rule.
- Closest text: among the three deciding texts, the most pairs reproduced, then the most pairs passing
  T1600's bar, then the smallest mean distance between the text's D and GC2a's D over its testable pairs.

## Commands

Python 3.14, standard library, `nice -n 10`, at most 2 processes.

```
python3.14 -B -s scripts/t1601.py check
python3.14 -B -s scripts/t1601.py texts   <dl> <research>
python3.14 -B -s scripts/t1601.py pairs   <dl> <research>
python3.14 -B -s scripts/t1601.py control <dl> <research>
python3.14 -B -s scripts/t1601.py score   <dl> <research>
bash scripts/t1601_repeat.sh <dl> <research> <scratch>
```

The last command remakes every output under `PYTHONHASHSEED` 0 to 4 and compares it byte for byte.
