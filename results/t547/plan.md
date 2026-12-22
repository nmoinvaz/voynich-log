# T547 plan: the scribe never joins more than a few half-word units

Issue #163. Written and committed before any T547 text was generated or scored.

## Hypothesis (the scribe's process)

The scribe is T544's. He has the Latin Bible, six tables and a deck of cards on the desk, spells one plaintext unit at
a time and sometimes does not lift his pen between half-word units. New habit: the word under his pen never grows past
k half-units. When it is full, he lifts. T544's excess word types and wide word lengths would then come from its long
chains of dropped spaces, and capping them would remove the excess while keeping the split share.

## The cap, exactly

- A prefix half and a suffix half count 1 half-unit each. A whole-word unit (one letter) counts 2.
- k in {2, 3}. After a part that brings the open word to k or more, the pen lifts.
- If a whole-word unit would take the open word past k (open word at k - 1), the pen lifts before it. So the cap never
  falls inside a unit: the space comes only between units.
- A forced space may fall between a prefix and its suffix. That splits the pair, as a lifted pen does in T544.
- The pen's random stream is drawn exactly as in T544; the cap only overrides "no space".
- A prefix and suffix that meet inside one glyph cannot be split and count 2. T544 had none.
- T544's line width is multiplied by cipher words per written word, expected from the pen rule. With a cap the
  expectation includes the forced spaces; it is computed exactly from the unit sequence. Unbounded k keeps T544's own
  formula.
- Everything else is T544's chosen cell, p_w .85, p_h .1, imported and not edited.

## The reader

T544's, unchanged, and not told the cap. Fallback fixed now: if it recovers less than 99% of the letters of a capped
control text at some k, the same reader told the cap (it tracks the open word's half-units, forbids more than k, and
takes a space as certain where the cap forces it) is used for every text of that k, and both figures are reported.

## Controls, run first

1. k unbounded reproduces `results/t544/B_seed660` (lines and layout) byte for byte.
2. T518's three controls of the slot-regular classifier pass.
3. T529's irregular/regular ratio on the Voynich reproduces .95 (A) and 1.09 (B).
4. T541's adjacent-pair regular-join share on the Voynich reproduces 8.2% (A) and 6.8% (B).
5. The reader recovers at least 99% of the letters of the control texts (B seed 630, k 2 and k 3).
6. On every text no written word exceeds k half-units, no spelling is shared between letters on any table, and no
   entry has a changed edge.
7. The reader recovers at least 99% of the letters on every verdict text.

A failure of 1-6, or of 7: control-failed, verdict texts not scored against the Voynich.

## Fit and verdict (issue #163)

Fit: B, seeds 480-482, k 2 and k 3, medians of three. A k is eligible if all three readings are at 99% or more and its
median split share is within 25% (relative) of Voynich B. Chosen: the eligible k with median types per 10k closest to
Voynich B; tie to the larger k. If no k is eligible, the k with all readings at 99% or more and types closest is still
run on the fresh seeds, but it cannot be favored. A is held out.

Verdict: seeds 690-694, A and B, at the chosen k. All figures are medians of five seeds, each section against its own
Voynich value.

- **favored**: the chosen k is eligible, and in both sections types per 10k within 10% (relative), word-length CV inside
  its trait band (max of 25% and .03), split share within 25% (relative), singletons within 10% (relative), and median
  T448 misses B at most 2, A at most 3.
- **refuted**: not favored, and no k (with readings at 99% or more) has median B fit types per 10k within 25% (relative)
  of Voynich B.
- **undecided** otherwise.

## Can the evidence go both ways?

Yes. The cap changes word types, word lengths, split share and singletons by amounts not known before the run, and it
may break the reader. This is not a blind design: every earlier part of the scribe was chosen after its own runs were
seen, on the same plaintext and target, and the cap was proposed after T544's word lengths were seen. Only the cap and
seeds 690-694 are new.

## Also reported, deciding nothing

The 12 traits per seed, `gates.py` measures, split share, singletons, types per 10k, word-length CV, edge excess, R,
T529 ratio, regular-join share, reader accuracy, and half-units per written word against T544's (both weighted as above
and as T544 counted pieces). Every scored text is saved.

## Settings and abstaining

As T544: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used. `PYTHONHASHSEED=0`,
`python3 -P -s -B`. Seeds are not replaced or added. A seed with no unambiguous spelling writes no text:
control-failed. T529's ratio abstains where a class has under 30 one-off words. Anything chosen after seeing results is
labeled exploratory.
