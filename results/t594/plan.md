## T594: are the joined one-offs two common words with the space left out? (plan, fixed before measuring)

### Hypothesis

The scribe copies from his exemplar and now and then does not lift the pen between two words he writes often. If so,
the two parts of a joined one-off also stand side by side, as separate words, elsewhere in the section, in that order
more often than reversed.

What would count against it: in-order adjacency no more frequent than after shuffling the words of each line.
What would favor it over chance co-occurrence: in-order above the shuffle while reversed is not.

### Texts

- Voynich A and B, running text as T592 (`V.U.V`, ZL3b).
- T581 verdict texts `results/t581/<A|B>_seed910..914` and T590 verdict texts `results/t590/<A|B>_seed950..954`.

No new text is generated. The planted control is the only edited text.

### Definitions

- **Split one-off** (T252, `scripts/t252_joins.py` lines 13-16): a word type counted once in the sample that cuts into
  two types each counted 5 or more times in the sample.
- **Several splits:** a one-off counts as adjacent if any of its splits qualifies. The share with more than one split is
  given.
- **In order:** a then b as consecutive words of one line of the sample. **Reversed:** b then a. The one-off itself is
  neither a nor b, so its own position cannot count. When a equals b one occurrence counts both ways.
- **Observed share:** split one-offs adjacent, over all split one-offs.
- **Expected share:** words shuffled within each line, 200 times, a fresh `Random(594)` per sample; the mean share. The
  one-off list does not change under the shuffle.
- **O/E:** observed over expected. With expected 0 it is not given.
- **Whole section:** the sample is the section. Five model seeds are pooled: summed observed counts over summed
  expected counts; the per-seed range is given.
- **4,000 words:** 20 random-page draws as T592 (`Random(594)` shuffles the page indices 20 times, whole pages until
  4,000 words or over). Common, one-off and adjacency are all taken inside the draw. O/E pools all draws (and seeds).
- **Part lengths:** lengths in glyphs of a and b; each split one-off has weight 1, shared among its splits.

### Controls (run first; a failure stops the task)

1. Split one-off counts equal T592's (`results/t592/t592.json`) for all 22 texts, at whole size and at 4,000 words. The
   4,000-word check uses T592's own draws (`Random(592)`), since the measurement's draws (`Random(594)`) differ.
2. Planted text: in Voynich B, take the positions where two consecutive words of a line are both common. Go through them
   in an order shuffled by `Random(5940)` and join a pair if neither word is already used, until 2% of those positions
   (rounded) are joined. The planted text's in-order O/E over all its split one-offs, whole section, must be 2 or more.
   This is the statistic the rule reads. The O/E over the planted joins' one-offs alone is printed as a diagnostic and
   decides nothing.

### Rule (the issue's; manuscript only, whole section)

- **Favored** (dropped spaces): in-order O/E >= 2 in both sections and reversed O/E < 1.5 in both.
- **Refuted:** in-order O/E < 1.3 in both sections.
- **Undecided:** otherwise.

The 4,000-word values and the model texts are reported beside and do not decide.

### Model split one-offs (description, no verdict)

T581 and T590 build a word from parts; the pen stays down between some parts. Their verdict texts are replayed with the
pen's parts recorded, accepted only if byte-identical to the stored text. Reported: the share of split one-offs written
as two or more parts, the share whose cut falls between two parts, and the share made from two or more cipher units.
Both sets call the generator with T535's run-together fusion at 0 (`t557_lift_boundary.generate`).

### Abstaining

No verdict if a control fails, a text is missing, or an expected share is 0.
