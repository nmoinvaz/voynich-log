# T572 plan: fewer tables with the inner pen lift

Issue #188. Written and committed before any T572 text was generated or scored.

This is not a blind design. T565 (F635) and T563 (F641) showed each lever's effect before this plan was written.

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, his card deck and only four of his six tables on the desk. After a table entry he
lifts his pen by the glyph he just wrote (p_f .85 after a word-final glyph, p_o .3 otherwise). Inside an entry, between
its two halves, he lifts by habit with chance p_h. Four tables give fewer spellings; the lifts set where words part. Both
together might reach the Voynich's edge coupling and split share at once.

## Base, and how the two changes combine

T557's and T563's lift scribe is built on T535's scribe (`t531_combined.gen`, h .4, r .05, edge-keeping revisions, chart
r2), the same scribe T565 restricts. So the base is shared. The one difference is how spaces are made:

- T535 and T565 place words with `t521.place`, running written words together at f .08;
- T557 and T563 replace that step with `t546.place` under `t557.place` (pen lifts). f is not used.

`scripts/t572_tables_lift.py` imports both and edits neither:

- T565's `setup` and `desk(4)`: alpha, beta1, beta2, beta3; 52 cards re-dealt (45, 4, 2, 1); a chart call for an absent
  table falls to a card; quire revisions cover the four tables only;
- T557's `generate("between", ...)` with `F.place = t557.place` and `t546.chance = t557.chance`;
- the lift reader has its own entry lookup (`t544.readings`), which T565 does not patch. The same rule is added to it: a
  chart call for an absent table counts as a card draw. With six tables it changes nothing.

Because the lift replaces run-together spacing, **p_h 0 with four tables does not reproduce T565** (the text also lacks
f .08 and has lifts between entries). The issue's second control is therefore run with the lift step switched off.

## Controls, run first

0. The final-glyph set from Voynich B words is b g l m n r u y.
1. Six tables with the lift reproduce `results/t563/{h000,h010}_{B,A}_seed780` byte for byte, lines and layout, and
   read the recorded share.
2. Four tables with the lift off (T535 spacing, f .08) reproduce `results/t565/B_seed800` byte for byte, lines and
   layout, and read the recorded share.
3. The reader recovers at least 98.5% of the letters of every control text and every later text. The bar is fixed here.
4. No shared spelling between letters on any table and no changed edge on any text.

Any failure is control-failed: it is reported and nothing more is scored.

## Grid and choice of p_h (B, fit seeds 480-482)

p_h in {0, .025, .05, .1}. Per p_h, medians over the three seeds; the reader is the lowest.

- **Eligible**: gates edge excess within 20% of Voynich B and split share within 15%.
- **Pick**: among eligible p_h, fewest of the 12 T448 traits missed. Ties go to the smaller sum of the two relative
  errors, then the smaller p_h. (The issue gives no tie order.)
- **If none is eligible** but some p_h has both within 25% (a case the issue leaves open): pick among those by the same
  order.
- **If none has both within 25%**: the verdict is refuted. The verdict seeds are still written and measured, at the p_h
  with the smallest of the larger relative error, as exploratory texts that decide nothing.

A is held out: it takes no part in the choice.

## Verdict (seeds 850-854 at the picked p_h, B and A)

- **control-failed**: any text under 98.5% recovery, or a shared spelling or changed edge.
- **refuted**: no p_h brings the B fit medians of edge excess and split share within 25% together.
- **favored**: in both sections the T448 edge trait and the R trait are each in band on at least 4 of 5 seeds, median
  types within 10%, median split share within 25%, median misses B at most 1 and A at most 2.
- **undecided** otherwise.

Also reported, deciding nothing: gates edge excess, h2 (characters and glyphs), singletons, near-repeat excess, all 12
traits and per-seed misses. After the verdict, A texts at seeds 480-482 per p_h are written for the graph; they enter no
rule.

## Can the evidence go both ways?

Yes. Four tables halved edge coupling in T565, and the lift raises it and split share together (T563), so their sum can
fall short of, hit or pass either target. Split share and coupling can also overshoot one while the other is short.

## Abstaining

Seeds are not replaced or added. A text with no unambiguous spelling is recorded as undecodable and its p_h is not
eligible. Anything chosen after seeing results is labeled exploratory.

Run: `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B`, at most two processes.
