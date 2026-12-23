# T1447 · Glyph distribution and positions within words

Base `fefcbf8fe7e56d554372675241c0bc6ef21848d8`. Before counting
use only #1050, scripts/modifier_test_result.md, scripts/glyph_dist.json,
tasks.csv:18,20 and findings.csv:18,20. Push this plan first. Commit
toy checks before scoring and commit blind counts before opening the
original code or dependencies. Use only the printed cutoff. The Hindi
and Hebrew fits are outside scope.

## Deciding rows and tolerances

Every printed manuscript cell below decides. Compare glyph sets, counts,
missing cells, classifications and calls exactly. For whole percentages
match the last printed digit (half unit .5 percentage point). For each
unrounded distribution share require the same numerical value at its
printed precision, with tolerance half a unit in its last decimal place
including the exponent. Require exact zero for printed 0.0. No draws.
No allowance for estimating frequencies. Exact cutoff .1%, strict
inequality before rounding. Supply counts and first, inner and last
shares even when the report gives no target for them.

* F017 supported. Check i as the inner-only modifier, h as the
  nonstarting EVA stroke, q as start-position and n and m as end-position
  forms. Interpret qualitative labels under the reviewed classifier,
  keeping descriptive edge dominance separate from the .1% modifier test.
  Check literal exceptions to “only” and “never” separately as prose
  caveats. The report itself shows less than 100% for q, n and m.
* F019 exploratory. Check 152256 glyphs and 34271 words, 21 types
  above .1%, top five covering 52%, relative change from A to B of
  +68% for e and −30% for o, q 99% first and n 99% last. Use pooled
  bench units provisionally. Recompute all summaries from counts.
* Support the recount if all deciding values match and both calls
  follow under the reviewed rule. Refute on a deciding mismatch
  with a concrete example. Undecided if a required check cannot run.
  Require passing toys, failing mutations and byte-identical reruns.

## Blind reconstruction

Read DATA/ivtff/ZL3b-n.txt in file order. Use numeric panels with
$L=A or B and P lines. Pick first bracket readings. Treat drawing
gaps, dots and uncertain commas as boundaries and strip other tags.
Use the early convention of deleting braced spans for the blind pass.
Discard words outside lowercase letters. Also recount retaining brace
contents after the blind commit. Check which reader each study used,
judge under its logged reading and report the committed values too.

Count individual letters for EVA and use cth, ckh, cph, cfh, ch and
sh before single letters for combined glyphs. Count every occurrence
in each group and pooled. Divide by all glyphs in the same alphabet
and group for text shares. Divide edge and strictly interior counts
by that glyph's uses. Initially count a singleton at both edges and
track it separately. Calculate ratios from unrounded counts.

The modifier report gives A / B provisionally. Test pooled start
share below .001 and split modifiers at end share below .001 for
inner-only, otherwise possible final form. Also supply group-specific
flags. Provisionally treat blank dashes as low-support cells and
recover the exact display filter from source. Use first or last as
dominant if it holds a majority of uses for the descriptive edge
labels, subject to the reviewed definitions. Record all differences
in parsing, denominators, cutoffs and coverage after the blind commit.

## Frozen T017 values

From scripts/modifier_test_result.md:4–46. Percentages are as printed.

Voynich, EVA letters:
| Glyph | Share of text | Starts a word | Ends a word | Modifier? |
|---|---:|---:|---:|---|
| o | 16% / 12% | 23% / 38% | 7% / 4% | no |
| h | 12% / 8% | 0% / 0% | 1% / 0% | yes, or end-of-word form |
| e | 7% / 12% | 2% / 0% | 1% / 0% | no |
| y | 8% / 10% | 16% / 9% | 82% / 91% | no |
| c | 9% / 6% | 58% / 50% | 0% / 0% | no |
| a | 6% / 8% | 8% / 16% | 1% / 0% | no |
| d | 6% / 7% | 56% / 18% | 7% / 4% | no |
| i | 7% / 6% | 0% / 0% | 0% / 0% | yes, inside words only |
| k | 5% / 6% | 18% / 10% | 1% / 1% | no |
| l | 5% / 6% | 3% / 20% | 72% / 51% | no |
| s | 4% / 3% | 65% / 65% | 23% / 13% | no |
| r | 4% / 4% | 4% / 9% | 84% / 76% | no |
| t | 4% / 3% | 17% / 16% | 2% / 1% | no |
| n | 3% / 3% | 0% / 0% | 99% / 99% | no |
| q | 2% / 4% | 99% / 99% | 0% / 0% | no |
| p | 1% / 1% | 29% / 39% | 2% / 2% | no |
| m | 1% / 0% | 1% / 1% | 97% / 97% | no |

Voynich, benches as one glyph:
| Glyph | Share of text | Starts a word | Ends a word | Modifier? |
|---|---:|---:|---:|---|
| o | 18% / 13% | 23% / 38% | 7% / 4% | no |
| e | 8% / 13% | 2% / 0% | 1% / 0% | no |
| y | 9% / 11% | 16% / 9% | 82% / 91% | no |
| a | 7% / 9% | 8% / 16% | 1% / 0% | no |
| d | 7% / 8% | 56% / 18% | 7% / 4% | no |
| i | 8% / 7% | 0% / 0% | 0% / 0% | yes, inside words only |
| ch | 8% / 6% | 56% / 55% | 0% / 0% | no |
| l | 6% / 6% | 3% / 20% | 72% / 51% | no |
| k | 5% / 6% | 21% / 11% | 1% / 1% | no |
| r | 5% / 4% | 4% / 9% | 84% / 76% | no |
| n | 4% / 4% | 0% / 0% | 99% / 99% | no |
| t | 3% / 3% | 22% / 17% | 2% / 1% | no |
| q | 2% / 4% | 99% / 99% | 0% / 0% | no |
| sh | 3% / 3% | 74% / 71% | 1% / 0% | no |
| s | 2% / 1% | 53% / 53% | 56% / 45% | no |
| p | 1% / 1% | 41% / 42% | 3% / 2% | no |
| m | 1% / 1% | 1% / 1% | 97% / 97% | no |
| cth | 1% / - | 74% / - | 1% / - | no |
| ckh | 1% / 0% | 46% / 6% | 1% / 0% | no |

## Frozen T019 values

From scripts/glyph_dist.json:1. Count is pooled. A and B are fractions.

| Glyph | Count | A | B |
|---|---:|---:|---:|
| o | 21944 | 0.18191850777919633 | 0.12765576228511075 |
| e | 17773 | 0.07913357713197586 | 0.133115811510425 |
| y | 15802 | 0.09456213619544285 | 0.10780532425525495 |
| a | 12606 | 0.07458940125073031 | 0.08637062323774318 |
| d | 11702 | 0.06563088308484626 | 0.08174985619041332 |
| i | 10792 | 0.07636379373769285 | 0.06849108380562602 |
| ch | 9935 | 0.08272563997143662 | 0.0576369963128165 |
| l | 9328 | 0.06260143249734923 | 0.06068293050932169 |
| k | 8987 | 0.048925626988076946 | 0.06342710032722575 |
| r | 6442 | 0.04806006967736351 | 0.039804607564855765 |
| n | 5730 | 0.038387466730140866 | 0.03730562130456513 |
| q | 5292 | 0.024149048968904855 | 0.03938025140744792 |
| t | 4981 | 0.03338887326077078 | 0.03242081042595928 |
| sh | 4174 | 0.02921255923657845 | 0.02663070641155003 |
| s | 2182 | 0.020946486919265143 | 0.011448186113180502 |
| p | 1258 | 0.006405124099279423 | 0.009071791631696576 |
| m | 907 | 0.007357237141064203 | 0.0053468875833388345 |
| cth | 841 | 0.011598467963560037 | 0.0028761917335420537 |
| ckh | 827 | 0.006729708090796962 | 0.004865950604943278 |
| f | 331 | 0.0020773375457122456 | 0.002216082155352074 |
| cph | 185 | 0.0024019215372297837 | 0.0006978301255151213 |
| g | 114 | 0.0014498084954450046 | 0.00044321643107041484 |
| cfh | 60 | 0.0007573626468742561 | 0.00023575342078213554 |
| x | 21 | 0.0 | 0.00019803287345699386 |
| b | 15 | 0.0002813061259818666 | 1.8860273662570844e-05 |
| j | 10 | 0.00012983359660701535 | 3.772054732514169e-05 |
| u | 7 | 0.00010819466383917946 | 1.8860273662570844e-05 |
| z | 4 | 6.491679830350768e-05 | 9.430136831285422e-06 |
| h | 3 | 0.0 | 2.8290410493856265e-05 |
| c | 2 | 2.163893276783589e-05 | 9.430136831285422e-06 |
| v | 1 | 2.163893276783589e-05 | 0.0 |
