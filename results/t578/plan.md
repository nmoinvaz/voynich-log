# T578 plan: four tables, the inner lift and run-together words together

Issue #194. Written and committed before any T578 text was generated or scored.

This is not a blind design. T572 (F647) and T565 (F635) showed each habit's effect before this plan was written.

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, his card deck and four of his six tables on the desk. He lifts his pen by the
glyph he just wrote (p_f .85 after a word-final glyph, p_o .3 otherwise, p_h between the two halves of an entry). He also
keeps his old habit of running a word on into the one before it (f .08). T572 reached B's coupling, split share and
near-repeats but wrote 51% too many word types and too-variable word lengths. The habit should bring both down while the
lift keeps the coupling.

## How the two spacing habits combine (fixed here)

Spaces can fall only at two kinds of boundary.

- **Inside an entry** (between the two halves): the lift alone decides, with chance p_h of a space. The run-together
  habit does not act here. In T535 it only ever ran one entry's word on into the next.
- **Between entries**: two habits in order. First the lift: the pen leaves the sheet with chance p_f or p_o, by the last
  glyph written. Second, only where the pen was lifted, the run-together habit: with chance f he sets the next word
  against the last one anyway, so no space appears.
- **Both apply at one boundary** (the pen would stay down and he would run the word on): there is one join, nothing more.
  So the chance of a space between entries is (1 - f) times the lift chance.
- A run-on word, like a pen-down one, stays on the line even past its width and does not count toward the line's word
  quota, as in both T535 and T546.

Implementation: `scripts/t578_tables_lift_joins.py` imports `t572_tables_lift.py` and edits no earlier script. It wraps
`t546.chance` so that a between-entry chance is multiplied by (1 - f). The two independent habits are thus one draw per
boundary from the lift's "pen" stream. The same wrapped chance sets the line-width estimate and is what the reader
assumes, so the reader is told both habits. At f 0 the factor is exactly 1.

## Controls, run first

1. f 0 reproduces `results/t572/{B,A}_seed850` (p_h .1) byte for byte, lines and layout, and reads the recorded share.
2. p_h 0 with the lift off (T535's placement, f .08) reproduces `results/t565/B_seed800` byte for byte, lines and layout,
   and reads the recorded share.
3. The reader recovers at least 98.5% of the letters of every control text and every later text.
4. No shared spelling between letters on any table and no changed edge on any text.

Any failure is control-failed: it is reported and nothing more is scored.

## Grid and choice of p_h (B, fit seeds 480-482, f .08)

p_h in {.025, .05, .1}. Per p_h, medians over the three seeds; the reader is the lowest.

- **Eligible**: gates edge excess within 20% of Voynich B and split share within 15%.
- **Pick**: among eligible p_h, fewest of the 12 T448 traits missed. Ties go to the smaller sum of the relative errors
  of edge excess and split share, then the smaller p_h (the issue gives no tie order; this is T572's).
- **Near**: B types per 10k, gates edge excess and split share all within 25%.
- **If none is eligible** but some p_h is near: pick among the near ones by the same order.
- **If no p_h is near**: the verdict is refuted. Verdict texts are still written, at the picked eligible p_h, or failing
  that at the p_h with the smallest of the largest of the three errors. They are then exploratory and decide nothing.

A is held out: it takes no part in the choice.

## Verdict (fresh seeds 880-884 at the picked p_h, B and A)

- **control-failed**: any text under 98.5% recovery, or a shared spelling or changed edge.
- **refuted**: no p_h is near on the B fit seeds.
- **favored**: in both sections the T448 edge trait and the R trait are each in band on at least 4 of 5 seeds, median
  types within 10%, median split share within 25%, median misses B at most 1 and A at most 2.
- **undecided** otherwise.

Also reported, deciding nothing: edge MI, singletons, word-length CV, h2 (characters and glyphs), near-repeat excess, all
12 traits and per-seed misses. After the verdict, A texts at seeds 480-482 per p_h are written for the per-p_h table; they
enter no rule.

## Can the evidence go both ways?

Yes. Joining 8% more boundaries lowers split share and may thin the types too little, or lower coupling out of band, so
the sum can pass or fail each target.

## Abstaining

Seeds are not replaced or added. A text with no unambiguous spelling is recorded as undecodable and its p_h cannot be
picked. Anything chosen after seeing results is labeled exploratory.

Run: `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B`, at most two processes.
