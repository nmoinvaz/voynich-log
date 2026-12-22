# T579 plan: four tables and the inner lift, with a cap on how far the pen runs

Issue #195. Written and committed before any T579 text was generated or scored.

This is not a blind design. T572 (F647), T578 (F648) and T547 (F625) showed each habit's effect before this plan.

## Hypothesis (the scribe's process)

The cipher scribe has the Latin Bible, his card deck and four of his six tables on the desk. He lifts his pen by the
glyph he just wrote (p_f .85 after a word-final glyph, p_o .3 otherwise, p_h between the two halves of an entry). He does
not run words together. New habit: the word under his pen never grows past a fixed size; when it is full he lifts.
T572 reaches B's coupling and split share but writes 51% too many word types and too-variable word lengths. Its long
written words hold many table entries. Capping them should bring both down while the lift keeps the coupling.

## The cap, and what counts as one entry (fixed here)

The issue says "entries per written word" and names T547's cap. T547's cap counts half-word units, and that count is
used unchanged:

- One entry is one half-word entry taken from a table: a prefix counts 1, a suffix counts 1.
- A whole-word spelling (one letter) counts 2. So does a two-letter spelling whose halves meet inside one glyph, which
  cannot be split.
- So cap 2 is one full prefix-suffix pair (or one whole word) and cap 3 is one and a half. The other reading of
  "entry" (one per plaintext unit, so that cap 2 allows two pairs) is not run.

At the cap:

- After a part that brings the open word to the cap or more, the pen is lifted and a space is written.
- If a whole-word spelling would take the open word past the cap, the pen is lifted before it and a space is written.
- A forced space may fall between a prefix and its suffix. That splits the pair, as any lift inside an entry does.
- The pen's random stream is drawn exactly as without the cap; the cap only overrides "no space".
- The line width is the mean written word of T572's rule, including the forced spaces, computed from the first 20,000
  units as T546 does. At cap 0 (unbounded) T546's own formula is used.
- The reader is T546's, unchanged and not told the cap. There is no told-reader fallback.

## Code

`scripts/t579_tables_lift_cap.py` imports `t572_tables_lift.py` and `t547_unit_cap.py` and edits neither. One new
placement function holds T546's placement with T547's cap lines; it serves both bases. Each base sets its own chance of a
space: T557's glyph-tied lift (T572) or T544's fixed p_w, p_h (T547).

## Controls, run first

1. Cap 0 reproduces `results/t572/B_seed850` (and `A_seed850`) byte for byte, lines and layout, and reads the recorded
   share.
2. The same placement at cap 2 on T547's base (six tables, T544's pen, p_w .85, p_h .1) reproduces
   `results/t547/B_seed690` (and `A_seed690`) byte for byte, lines and layout, and reads the recorded share.
3. The reader recovers at least 98.5% of the letters of every control text and every later text. The bar is fixed here.
4. No shared spelling between letters on any table, no changed edge, and no written word over the cap on any text.

Any failure is control-failed: it is reported and nothing more is scored.

## Grid and choice (B, fit seeds 480-482)

Cap in {2, 3}, p_h in {.05, .1, .2}. Per cell, medians over the three seeds; the reader is the lowest.

- **Eligible**: gates edge excess within 20% of Voynich B and split share within 15%.
- **Pick**: among eligible cells, fewest of the 12 T448 traits missed. Ties go to the smaller sum of the relative errors
  of edge excess and split share, then the smaller p_h, then the smaller cap (the issue gives no tie order).
- **Near**: B types per 10k, gates edge excess and split share all within 25%.
- **If none is eligible** but some cell is near: pick among the near ones by the same order.
- **If no cell is near**: the verdict is refuted. Verdict texts are still written, at the picked eligible cell, or failing
  that at the cell with the smallest of the largest of the three errors. They are then exploratory and decide nothing.

A is held out: it takes no part in the choice.

## Verdict (fresh seeds 890-894 at the picked cell, B and A)

- **control-failed**: any text under 98.5% recovery, a shared spelling, a changed edge or a word over the cap.
- **refuted**: no cell is near on the B fit seeds.
- **favored**: in both sections the T448 edge trait and the R trait are each in band on at least 4 of 5 seeds, median
  types within 10%, median split share within 25%, median misses B at most 1 and A at most 2.
- **undecided** otherwise.

Also reported, deciding nothing: edge MI, singletons, word-length CV and mean, h2 (characters and glyphs), near-repeat
excess, all 12 traits and per-seed misses.

## Can the evidence go both ways?

Yes. The cap removes joins, which raises split share and may push it or edge coupling out of band, and may thin types
too much or too little. It may also break the reader.

## Abstaining

Seeds are not replaced or added. A text with no unambiguous spelling is recorded as undecodable and its cell cannot be
picked. Anything chosen after seeing results is labeled exploratory.

Run: `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B`, at most two processes.
