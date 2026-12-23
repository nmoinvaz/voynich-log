# T1646: does verse-per-line Latin drift along the line by its own null?

**Verdict: control-failed.** The Vulgate's Q has p = .0927 on its deciding cut. The issue's rule reads that
as refuted. The plan does not, because the Vulgate's planted control could not reach its bar (forecast
before any position was read). The one deciding prose text, the CREMMA Latin lines, shows no drift
(p = .2245). The question stays open.

Plan: `plan.md`, with two notes added before any D of a text was computed. Issue #1249.

![Each text's Q/k against its own 10,000 within-line shuffles](q_null.svg)

## Deciding values

| Value | Found | Bar | Met |
|---|---:|---|---|
| Vulgate, forecast share of planted copies with p below .01 | 0.8396 | 0.90 or more | no |
| CREMMA, planted copies with p below .01 | 20 of 20 | 18 or more | yes |
| CREMMA, unplanted copies, whole / own | 0 / 0 of 20 | 1 or fewer each | yes |
| Dioscorides (Greek), planted copies with p below .01 | 19 of 20 | 18 or more | yes |
| Dioscorides (Greek), unplanted copies, whole / own | 2 / 0 of 20 | 1 or fewer each | no |
| Vulgate Q, p, for supported | .0927 | below .01 | no |
| Vulgate Q, p, for refuted | .0927 | above .05 | yes, barred by the control |
| CREMMA Q, p, for supported | .2245 | above .05 | yes |

Dioscorides is undecidable and was not scored. No D of it was computed.

## Readings

| Reading | Verdict |
|---|---|
| The plan's (deciding) | control-failed |
| The issue's rule alone, with no control on the Vulgate | refuted |
| Without the Greek Dioscorides | control-failed, as above |
| Dioscorides' unplanted bar read on own copies only | unchanged: a Vulgate p above .05 decides without it |

## Q/k per text

Q/k is Q over the number of classes. GC2a's is 8.08 (T1633, 12 classes, 12,773 twin tokens).

| Text | Classes | Twin tokens | Q | Q/k | p | Deciding |
|---|---:|---:|---:|---:|---:|---|
| Vulgate, cut | 15 | 9,320 | 23.13 | 1.54 | .0927 | yes |
| CREMMA | 17 | 9,320 | 21.58 | 1.27 | .2245 | yes |
| Pliny, poured | 3 | 3,409 | 0.66 | 0.22 | .8749 | no |
| Vulgate, whole | 15 | 29,707 | 87.94 | 5.86 | .0001 | no |

p = .0001 is the smallest reachable: the whole Vulgate is above all 10,000 of its shuffles.

Classes carrying most of Q, not deciding:

| Text | Classes and their share of Q |
|---|---|
| Vulgate, cut | `i/u` 40.5%, `a/i` 8.9%, `q/t` 8.5% |
| Vulgate, whole | `i/u` 40.1%, `e/i` 13.7%, `a/i` 9.8% |
| CREMMA | `a/i` 30.9%, `i/t` 21.8% |
| Pliny | `i/o` 78.9% |

The Vulgate's `i/u` pairs are `ait`/`aut`, `filiis`/`filius`, `ibi`/`ubi`, `meis`/`meus` and `tuis`/`tuus`.

## The deciding Vulgate cut is a low one

The cut keeps 31% of the Vulgate's twin tokens. 20 other cuts of the same size, not deciding, with p from
1,000 shuffles each:

| Value over 20 other cuts | Found |
|---|---:|
| Q/k, lowest / median / highest | 1.44 / 2.28 / 3.91 |
| Cuts with p below .01 | 12 |
| Cuts with p from .01 to .05 | 7 |
| Cuts with p above .05 | 1 |

The deciding cut's Q/k of 1.54 is above only one of them. So the Vulgate's p depends on the draw, and
neither `refuted` nor a drift-free Vulgate should be read from it. The values above are now seen. A new
test that reuses these texts cannot treat them as unseen.

## What the plan got wrong

- **The cut left the Vulgate too weak.** The plan cut it to CREMMA's count, as the issue says, and only
  then forecast its power. It could no longer refute.
- **One cut decided.** A single random cut of 31% of the text carries the unit verdict. The median of
  many cuts, or an exact SD with Q/k as in T1637, would not ride on one draw.
- **The whole-copy unplanted arm tested nothing.** Such a copy is a draw from the null itself, so it has p
  below .01 one time in 100 by construction. The bar of 1 in 20 could only fail by chance (1.7%), and it
  did for Dioscorides. The other reading of the arm gave 0 of 20.
- **Wording.** "Undecidable" could be read to cover the Vulgate. A note before any position was read
  settled it.

## Other notes

- The control shows power against +.03 in every class at once. It does not show power against a drift in
  one or two classes.
- The calibrated move probabilities were .108 to .129. The mean signed D of a class over its 20 planted
  copies was +.023 to +.038 (`control.md`).
- The self-check failed on its first run: it expected 4 twin tokens in toy lines that hold 5. The
  expectation was wrong, not the counter. It was fixed before any phase ran.
- No value depends on set order, so two hash seeds were run, not five.

## Commands

Python 3.14, standard library, at `nice -n 10`, at most 2 processes. `<dl>` is the repo's `dl` folder.
Inputs are checked against `results/t1637/SHA256SUMS` on every load.

| Command | Exit | Note |
|---|---:|---|
| `python3.14 -B -s scripts/t1646.py check` | 1 | first run, wrong expectation in the check |
| `python3.14 -B -s scripts/t1646.py check` | 0 | |
| `bash scripts/t1646_run.sh forecast <dl> <scratch>` | 0 | seeds 0 and 1, byte-identical |
| `bash scripts/t1646_run.sh control <dl> <scratch>` | 0 | seeds 0 and 1, byte-identical |
| `bash scripts/t1646_run.sh score <dl> <scratch>` | 0 | seeds 0 and 1, byte-identical |
| `python3.14 -B -s scripts/t1646_graph.py` | 0 | `q_null.svg` |
