# T1646 plan: does verse-per-line Latin drift along the line by its own null?

Issue #1249. A new test, not a recount. Measure only. Written and pushed before any position of any Latin
or Greek text is read.

## Note after the forecast, 2026-12-23 10:36 PST, before any position is read

The forecast (`forecast.md`) puts the Vulgate at q = 0.8396, below 0.90, so its control is not run. "A text
... is undecidable" below is about the prose texts. For the Vulgate a missed forecast or control has the
one effect stated after it: a p above .05 cannot read as `refuted`. The Vulgate is still scored. Pliny
(q = 0.5764) is scored as reported, with no control.

## Note on the Dioscorides, 2026-12-23 10:47 PST, before any D of a text is computed

The coordinator confirmed that the Dioscorides on disk is Greek, and that the Latin in the file is its
footnote apparatus. It stays a prose text, since the prose arm needs only arbitrary line breaks, and is
read as **Greek prose**. T1637's loader drops the notes and keeps runs of Greek letters only, so no Latin
letter is folded into it. Its committed class list is all Greek. The control was running when this was
written.

## Question

If each written line is a unit of text, grammar may give one-letter twins (`eum`/`eam`) different places
along the line. The Vulgate one verse a line should then drift, and prose broken at arbitrary points
should not.

## What has been seen

T1637's committed class lists, type counts, words per line, line lengths, shuffle SDs and its control on
planted CREMMA copies. That control showed that all-class joint plants give erratic D per copy. GC2a's Q
from T1633. No D of any Latin or Greek text: T1637 computed none. "Choice" marks a step the issue leaves
open.

## Texts, classes, units

T1637's, unchanged: its loader, folding, class lists (`results/t1637/classes.json`) and input hashes
(`results/t1637/SHA256SUMS`). A phase stops if an input or a class list differs. One letter is one unit.
Positions 0 and last are never read.

| Name | Lines | Role | Eligible classes | Mid-line twin tokens |
|---|---|---|---:|---:|
| vulgate | one verse a line, 6 to 14 words | unit, deciding | 15 | 29,707 |
| dioscorides | Greek, poured into GC2a B's line lengths | prose, deciding | 7 | 12,174 |
| cremma | the manuscripts' own lines | prose, deciding | 17 | 9,320 |
| pliny | books 20 to 27, poured | prose, reported | 3 | 3,409 |

The Dioscorides on disk is Greek, not Latin. The issue names it, so it stays deciding. The README gives
the verdict without it too, not deciding.

## The cut

Each deciding text is cut to 9,320 mid-line twin tokens, the smallest deciding text's count (CREMMA's).
Pliny has fewer and is used whole. **Choice:** one cut per text, `random.Random("1645:<text>:sub")`, made
once by T1637's `subsample`. Dropped tokens keep their slots and are blank. CREMMA keeps every token.
The forecast, the control copies and the score all use that one cut.

## Statistic

T1600's D per class. T1633's Q, the sum over classes of (D / SD)^2. Q/k is Q over the number of classes.
SD is the SD of D over 10,000 within-line shuffles of the mid-line words, seed 1645. p = (1 + shuffles
with Q at or above the observed Q) / 10001, from the same shuffles.

A within-line shuffle of a copy has the same line contents as the text, so every copy of a text shares
the text's null. One null per text is computed.

## Forecast, before the control

From type counts, line contents and line lengths. A forecast copy's D for a class is .03 plus that
class's D in one null shuffle, drawn separately for each class. q is the share of 10,000 forecast copies
with p below .01. The plant's own noise is left out.

**Choice:** a text with q below 0.90 (fewer than 18 of 20 expected) cannot reach the bar. It is
undecidable and its control is not run. P(18 or more of 20) is reported.

## Positive control, scored first

Per text, on the cut.

- **Plant.** Each class gets its own copy: mid-line words shuffled within each line, then T1600's
  rightward move of the class's family words with probability p. p is found per class and text by
  T1600's `calibrate` (bisection, 200 copies) to a mean D of +.03. **Choice:** calibration runs on the
  lines holding a mid-line token of the class. Other lines cannot change that class's D.
- **Planted copy.** D for each class from its own planted copy, pooled into one Q. 20 copies.
- **Unplanted copies, two readings.** **Choice:** both must meet the bar.
  - whole: one shuffled copy, every class read from it (a draw of the null);
  - own: each class read from its own unplanted copy, as the planted arm is built.

| Arm | Bar |
|---|---|
| planted | p below .01 in 18 or more of 20 |
| unplanted, whole | p below .01 in 1 or fewer of 20 |
| unplanted, own | p below .01 in 1 or fewer of 20 |

A text that misses a bar, or the forecast, is undecidable. If both deciding prose texts are undecidable,
the verdict is **control-failed** and no text is scored.

**Choice:** the same control is run on the Vulgate. It gates only `refuted`: a Vulgate p above .05 says
nothing if the Vulgate cannot show a planted drift. Pliny's control is reported and gates nothing.

The planted arm gives each class its own +.03. It shows power against drift in every class, not against
a drift in only one or two.

## Decision

On each text's observed Q over its cut.

| Vulgate p | Decidable prose p | Verdict |
|---|---|---|
| below .01 | every one above .05 | supported |
| above .05 | any | refuted |
| any other case | | mixed |

`refuted` becomes `control-failed` if the Vulgate misses its own control. **Undecided** if the runs under
PYTHONHASHSEED 0 and 1 differ in any byte. No value should depend on set order.

## Reported, not deciding

- Q/k per text beside GC2a's 8.08, and each class's D, SD, z and share of Q.
- Each of the Vulgate and Dioscorides over its whole text, against its own 10,000 shuffles.
- 20 other cuts of each of the two (seeds `1645:<text>:other:<k>`), p from 1,000 shuffles each.
- Pliny.

## Code and commands

`scripts/t1646.py` imports `scripts/t1637.py` and, through it, T1600, T1619 and T1633, unchanged.
Python 3.14, standard library, at most 2 processes at `nice -n 10`.

```
python3.14 -B -s scripts/t1646.py check
bash scripts/t1646_run.sh forecast <dl> <scratch>
bash scripts/t1646_run.sh control  <dl> <scratch>
bash scripts/t1646_run.sh score    <dl> <scratch>
```

`t1646_run.sh` runs a phase under hash seeds 0 and 1 and compares the outputs byte for byte. The
forecast is committed before the control, and the control before the score.
