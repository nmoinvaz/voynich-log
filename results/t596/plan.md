# T596 plan: does the cut in a joined one-off carry the coupling of a space?

Issue #212. Written and committed before anything was measured.

## Hypothesis (the scribe's process)

The scribe copies word after word and now and then does not lift his pen between two words. The pair of glyphs at the
join is then the pair a space would have held: the end of one word and the start of the next, chosen as he chooses them
across any space. A one-off built inside a word (a stem and an ending from memory, a slip) has no reason to show that
link at the point where it happens to cut into two common words.

Against it: the coupling at the cut differs from the coupling across spaces. For it: they agree in the manuscript and
differ in texts whose one-offs are known not to be dropped spaces (T581, T590, run-together fusion 0).

## Texts

- Voynich A and B, running paragraph text of ZL3b, as T594 loads it (`V.U.V`), lines as written.
- T581 verdict texts `results/t581/<A|B>_seed910..914`, T590 verdict texts `results/t590/<A|B>_seed950..954`.

No new model text is generated. The planted controls are the only edited texts.

**Glyph tokens**: those of T448's edge trait (`scorecard.structure` / `vx.glyphs`, pattern
`cth|ckh|cph|cfh|ch|sh|[a-z]`). `ch`, `sh` and the benched gallows are one glyph; every `e` and `i` is its own.

## Definitions

- **Split one-off** (T252, via `t594_dropped_spaces.split_oneoffs`): a word type counted once in the section that cuts at
  a glyph boundary into two types each counted 5 or more times in the section.
- **One cut per one-off**: the cut with the largest product of the two parts' counts; a tie goes to the leftmost.
- **Cut pair**: last glyph of a, first glyph of b.
- **Excess**: plug-in MI of the pairs (bits) minus its mean over 200 shuffles of the second glyphs among the pairs,
  `Random(596)`, a fresh one for each pair list.
- **S**: excess over the cut pairs, one pair per split one-off.
- **E**: excess over the pairs across every real space, within a line, whose two words are both common (5+) in the same
  text. The shuffle is over all those pairs of the section.
- **D** = S - E.
- **SE**: standard deviation of S over 1,000 bootstrap samples of the split one-off types (with replacement,
  `Random(5961)` per text). E is held fixed. Each bootstrap sample takes its null from 20 shuffles of the same generator
  (200 per sample would cost ten times as much for a null whose own noise is small beside SE).

## Controls (run first)

Voynich B. The positions where two adjacent words of a line are both common are shuffled by `Random(5960)`; in that
order a pair is joined if neither word is already used, until 2% and 5% of the positions (rounded) are joined. Each dose
starts from a fresh `Random(5960)`. Common words, split one-offs and E are recomputed on the planted text.

- **Shift**: the move of D from its unplanted value toward 0, `(D_planted - D_unplanted) * -sign(D_unplanted)`.
- **SE for the control**: the larger of the unplanted and the planted SE.
- **Pass**: shift at 5% >= 2 SE. Otherwise the verdict is **control-failed**: the model texts and Voynich A are not
  measured, and the hypothesis gets no verdict. Unplanted B is measured in any case, as the control needs it.
- 2% is reported and decides nothing.
- **Diagnostic**: D over only the split one-offs made by the planted joins (same cut rule, same E), and the share of them
  whose chosen cut is the planted join. Decides nothing.

## Rule (the issue's)

For the model texts the D and SE of a set and section are the medians over its five seeds.

- **Favored** (dropped spaces): |D| <= 1 SE in Voynich A and in Voynich B, and |D| > 3 SE in T581 A, T581 B, T590 A and
  T590 B.
- **Refuted**: |D| > 3 SE in Voynich A and in Voynich B.
- **Undecided**: otherwise.

## Reported beside, deciding nothing

S, E, D, SE and the number of split one-offs per text set and section; the share of one-offs with more than one cut;
E recomputed at S's size (mean excess over 200 samples of the across-space pairs, as many as there are cuts,
`Random(596)`), to show how much of D could come from the two pair counts differing; the top 10 cut pairs of the
manuscript beside the top 10 across-space pairs.

## Can the evidence go both ways?

The control decides that: D has to move when dropped spaces are put in on purpose. It can fail if the unplanted D is
already near 0 or if 5% is too small a dose beside the other one-offs.

## Abstaining

No verdict if a control fails, a text is missing, or a section has fewer than 100 split one-offs. Anything chosen after
seeing results is labeled exploratory.
