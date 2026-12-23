# T1633: do the other glyph choices drift along the line, pooled?

**Verdict: supported.** Pooled over T1619's 12 substitution classes, GC2a's mid-line drift is far past the
shuffle null: Q = 96.99, p = .0001. None of 10,000 shuffles reaches it, and the largest gives 48.00. So
drift reaches choices other than ch/sh, o/qo and t/k. It does not reach all of them evenly. Rule and
choices: [plan.md](plan.md).

![GC2a's Q against its shuffle null](q_null.svg)

## Deciding values

| Value | Result | Bar | Met |
|---|---:|---:|---|
| Planted copies with p below .01 | 19 of 20 | 18 or more | yes |
| Unplanted copies with p below .01 | 0 of 20 | 1 or fewer | yes |
| GC2a observed p (Q = 96.99) | .0001 | below .01 | yes |

The control was committed and posted on the issue before any observed D was computed
([control.md](control.md)). Planted at T1619's own move probabilities, a reading that decides nothing, it
also passes 19 of 20.

## Per class

D is X minus Y mean rightwardness within twin pairs, and z is D over its shuffle SD. Signs do not decide.
Full tables: [score.md](score.md).

| Class X/Y | Twins | D | z | Share of Q | Further right |
|---|---:|---:|---:|---:|---|
| `d/e` | 9 | +.0548 | +5.49 | 31.1% | `d` |
| `ch/d` | 6 | -.0783 | -5.04 | 26.2% | `d` |
| `a/o` | 16 | +.0400 | +4.29 | 19.0% | `a` |
| `k/sh` | 5 | +.0742 | +3.61 | 13.5% | `k` |
| `d/k` | 9 | +.0279 | +1.89 | 3.7% | `d` |
| `ckh/d` | 5 | -.0359 | -1.69 | 2.9% | `d` |
| `ch/k` | 7 | -.0257 | -1.39 | 2.0% | `k` |
| `e/o` | 6 | +.0212 | +1.10 | 1.3% | `e` |
| `l/r` | 18 | -.0033 | -0.46 | 0.2% | `r` |
| `l/o` | 5 | -.0057 | -0.31 | 0.1% | `o` |
| `cth/d` | 5 | -.0047 | -0.25 | 0.1% | `d` |
| `o/y` | 6 | -.0009 | -0.07 | 0.0% | `y` |

Leaving out any one class still gives p = .0001. The length-stratified difference has D's sign in 11 of 12
classes; the exception is `o/y`, where D is near 0.

The form with fewer strokes is further right in **6 of the 7** classes whose two forms differ in stroke
count. This has no null and decides nothing. It counts `cth/d` (z -0.25) the same as `d/e`.

## What it shows and what it does not

- **Not the three pairs leaking in.** Six classes swap a glyph of `ch sh k ckh cth`. The other six
  (`a/o d/e e/o l/o l/r o/y`) alone give Q = 50.13, p = .0001. The first six give Q = 46.86, p = .0001.
  Neither split decides.
- **Not every choice.** `d/e`, `ch/d`, `a/o` and `k/sh` carry 90% of Q. The other eight have |z| under 1.9.
  `l/r` is the best measured class (null sd .0071) and shows nothing.
- **Not the cause.** The test cannot tell a habit of the hand from a property of these particular glyphs or
  of the words that hold them.
- **IT2a, exploratory, no control:** 9 classes, Q = 78.60, p = .0001. `d/e`, `ch/d` and `a/o` have the same
  signs and similar sizes as in GC2a. `k/sh` is not eligible there.

## What the plan got wrong

- **The plant is not a clean ±.03 per copy.** Classes share words, so one class's plant, with its own random
  sign, adds to or cancels another's D. The move probabilities give a mean signed D of .030 per class over
  200 calibration copies. Over the 20 gate copies the per-class means run from +.016 to +.042. From copy to
  copy, `ch/d` and `ch/k` scatter by more than twice their null SD ([plant.md](plant.md)).
- **The forecast of planted Q was low.** The plan's figures imply about 76. The copies average 99. The one
  copy that missed (Q 27.65, p .0111) is one where the plants partly cancelled: four classes came out
  opposite to their planted sign.

| Reading of the positive control | Planted copies passing | Verdict |
|---|---|---|
| As planned: all 12 planted together | 19 of 20, run | supported |
| A clean ±.03 in every class | not run; forecast to pass, Q about 76 against a cut of 28 | supported |

## Code and departures

`scripts/t1633.py` imports `scripts/t1619.py` and through it `scripts/t1600.py`. Neither is edited. The
class list and twins are T1619's committed `pairs.json`, and D is T1600's `statistic`, as T1607 ran it.
The wrapper adds the joint null, Q and the joint plant.

## Commands

From the repository root, `nice -n 10`, Python 3.14 standard library, at most 2 processes. `<dl>` is the
download folder.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1633.py check` | 0 |
| `bash scripts/t1633_run.sh control <dl> <scratch>` | 0 |
| `bash scripts/t1633_run.sh score <dl> <scratch>` | 0 |
| `python3.14 -B -s scripts/t1633_graph.py` | 0 |
| `python3.14 -B -s scripts/t1633_plant.py` | 0 |

`t1633_run.sh` makes a phase under `PYTHONHASHSEED` 0 and 1 and compares them. Both phases are
byte-identical. The graph and `plant.md` were each made twice and match. No value depends on set order.
