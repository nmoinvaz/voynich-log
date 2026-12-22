# T683 plan: can a scribe who avoids the opener above, and glances after his tally, make the opening tie?

Issue #290. Written and committed before any T683 text was generated. Generated text only. The manuscript enters as numbers earlier tasks
report (`results/t649/t649.json`, `results/t606/t606.json`, `results/t632/t632.md`, `results/t595/runs_*.json`, and T677's same-opening
values, which the controls recompute from ZL3b). Nothing else of the manuscript is computed here.

## Hypothesis

T666's glance failed (MI z at most 1.7 A, 2.5 B) because T649's tally respells the opener it was handed, and it never touched A's
same-opening avoidance (O/E .387 A, .579 B in the manuscript). A scribe whose tally weighs the seven pairs and who avoids the opener
above may reach the MI z, q above ch and the shares together.

## The scribe

T666's scribe unchanged (T649's arm c: Latin into cipher, tally of y, t, ch openers against T632's later-line shares, breaks, glance at the
opener above toward T658's seven pairs), plus two additions.

**Avoidance v.** An option whose first glyph equals the opener of the line above gets weight 1/(1+v). Pair weight is 1+w as in T666. Both
multiply: an option's glance weight is `(1+w if its first glyph pairs with the opener above else 1) / (1+v if it repeats the opener above else 1)`.
The seven pairs never repeat an opener, so the two never meet on one option.

**Order.** The glance acts at each later line start, as in T666 (paragraph first lines are not opened by the hand).

- `before` (T666's order, generalized). He draws his first thought. Let `top` be the largest glance weight among his options. The thought is kept
  with probability `weight(thought)/top`. Otherwise he draws again from his options by card weight and keeps a draw with probability
  `weight(draw)/top`, until one is kept (his own stream `Random("glance <seed>")`, as T666). T649's tally then runs on the kept spelling, and its
  own draw among the spellings of the closest kind is also weighted by the glance weight. At v = 0 this is T666's code path, draw for draw.
  The glance acts only if v > 0 or the opener above is one of y, o, d, s, q and w > 0, as in T666.
- `after`. T649's tally runs first, untouched and with no glance in its draw, and settles the kind and the spelling. The spellings the tally leaves
  are all of his options of the closest kind. The glance then acts on that spelling as above, with `top` the largest glance weight among those
  options: kept with probability `weight/top`, else a redraw among those options by card weight, kept with the same chance. The tally cannot undo it.
  At w = v = 0 this is T649's arm c.

The kind-level choice (y, t, ch, other) stays the tally's in `after`. In `before` the tally can overrule a glance pick of another kind.

## Grid

| | |
|---|---|
| order | before, after |
| w | 0, 2 |
| v | 0, 1, 2 |
| Seeds | 980-984 |
| Sections | A and B, T595's settings, T649's targets (T632, later lines) |

12 cells, 120 texts. The two w = v = 0 cells are T666's w 0 and T649's arm c. Fixed before any text. Seeds are not replaced or added.

## Measures

Per text, as T666 computes them (T649's `counts`, T549's MI z through `t649_report.py beside`, T643's exact q above ch expectation,
T448 traits and bands), plus the **same-opening O/E as T677's `same_opening` computes it** (lag-one over all same-page line pairs, a page being
one T595 page; the manuscript's .387 A, .579 B). This is not the `open` T649 and T666 report (T649's within-paragraph measure, .480 A, .771 B).
Voynich values: MI z 15.29 A, 11.63 B; q above ch ratio 1.683 A, 1.713 B; same-opening .387 A, .579 B.

## Rule (issue #290)

A seed **passes** in a section when, on that seed, all three later-line shares are within 20% (relative) of T649's targets, MI z is at least 0.8 of
the manuscript's (12.2 A, 9.3 B), the same-opening O/E is within 20% of the manuscript's, and q above ch over its expectation is within 20% of the
manuscript's ratio.

- **Can**: some cell other than w = v = 0 has at least 4 of 5 passing seeds in A and in B, and holds at least as many fitted traits as T649's arm c
  in each section. "Held" is T666's count: of the T448 traits T595's own texts hold, how many are in band on at least 3 of 5 seeds. T649's arm c holds
  8 of 10 in A and 10 of 10 in B.
- **Cannot**: no cell brings the median MI z over the five seeds above 5 in either section.
- **Partial** otherwise.
- **Control-failed** if any control below fails. A cell with an unreadable or inconsistent text cannot give "can".

## Controls, run first (texts from stage a)

0. The same-opening function applied to ZL3b gives .387 A and .579 B.
1. w = v = 0, both orders, A and B, seeds 980-984: every text (lines and layout) equals T666's w 0 file byte for byte
   (`git show origin/agent/t666-opener-glance:results/t666/w0/<file>`).
2. Every text reads back (T595's `sound`, at least 98.5% of letters, and no opener misread), T649's tally agrees with the text, every later line start
   is seen, and every kept first thought is reproduced after the restore (`before`).
3. Made-up tables: every word may also open with y, t, s, o, d, q, ch or sh, each carrying the mean card weight of the word's options. Seed 980, A and B,
   both orders: v 2 (w 0) gives fewer adjacent same-opening later lines than v 0, and w 2 (v 0) in `after` gives more of the seven pairs than w 0.
   These texts are not readable and are used for nothing else.
4. Reported with the grid: `before`, w 2, v 0 equals T666's w 2 texts byte for byte on all ten seeds. This tests that the generalization reduces to
   T666's code. A mismatch makes the run control-failed.

Controls 0 to 3 gate every other cell. The texts of the grid are not committed; their sha256 are in `hashes.json`.

## Reported beside, deciding nothing

Per cell and section, medians: the six shares (three per section), MI z, same-opening O/E, q above ch and its expectation; the seven pairs against T658's
exact means; how often the glance acts (weighed, set aside, tally respells, paired, repeated); the 12 T448 traits; a graph of MI z and same-opening O/E
by cell.

## Can the evidence go both ways?

Yes. In `after` the tally has already fixed the kind, so the glance and the avoidance can only choose among spellings of one kind. Where the
closest kind offers no spelling of a pair, or only spellings that repeat the opener above, they cannot act, and MI z may stay near T666's. "Can"
also needs four statistics together on four seeds of five in each section. A "can" would show only that his tables allow it: the pairs and the
avoidance are handed to him from the manuscript, as T649's targets were.

## Abstaining

A text that runs out of plaintext makes its cell control-failed. No cell, seed or rule is changed after text exists. A code change after text exists
is a bug fix recorded in the report, and the affected texts are regenerated. Anything chosen after seeing results is labeled exploratory.
