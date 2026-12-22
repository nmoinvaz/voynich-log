## T615: small samples split more because the vocabulary is local (plan, fixed before any scoring)

### Hypothesis

At 4,000 words the manuscript's split share is 23.7% (A) and 19.3% (B) against 7% in the T595 scribe pair (F664, F668),
though the whole sections match in B. If a scribe's words are local, so that each page repeats its own common words, a
sample of whole pages makes those local words common (seen 5 or more times) and the one-offs built from them split. A
sample of words taken from all over the section has no such pages: a local word is rarely seen 5 times in it. The
model scribes (T595) write each page from the same distribution, so for them the two draws agree.

The strongest alternative: the manuscript's gap at small size comes from something other than locality, such as
a different word-frequency tail or a join structure, which both draws would show alike. Then Voynich (w) stays near (p).

### Definition (imported unchanged)

`t592_split_size.py` `point` and `curve` (split share from `t252_joins.joins`: one-off types that cut into two types
each seen 5 or more times, over all one-off types). Sizes 1,000, 4,000, 8,000 (the 2,000 and whole-section points that
`curve` also returns are kept in the json, and decide nothing).

### Texts

- Voynich A and B as T592 loads them (`V.U.V`).
- T595 A and B seed 980 (`results/t595/{A,B}_seed980`), rebuilt with `t588_section_habits.rebuild`.

### Draws, 200 per text and mode

- (p) random pages: `Random(615)` shuffles the page indices 200 times; a draw takes pages until the size is reached
  or passed (T592's `curve`). Texts of one section share the page orders.
- (w) words from the whole section: for each (p) draw and size, take the same number of words as that (p) sample
  holds (its realized count, at or above the nominal size), as positions drawn uniformly without replacement from all
  positions of the section (`Random("615 w")`), then sorted into running order. Split share is computed from word
  counts, so the order of the sample cannot enter; it is kept only so the sample reads as a stretch of the section.
- The statistic is the median over the 200 draws, with the lowest and highest single draw.

### Controls (run first, output kept; a failure stops the task and the Voynich is not scored)

1. T592's (p) values reproduced: `t592_split_size.curves` (Random(592), 20 draws) on Voynich A and B equal
   `results/t592/t592.json` (`texts[...]["random"]` and `["page"]`) at every size within 1e-12; the T595 seed 980
   texts' whole-section split share equals `results/t595/t595.json` within 1e-12.
2. Planted locality: each T595 seed 980 text rebuilt page by page, every page's words resampled with replacement from
   that page's own words (page word counts kept, `Random("615 planted <L>")`). Passes if the planted text's (w) median
   at 4,000 words is more than 10% below its (p) median in both sections.
3. No locality: each T595 seed 980 text with its words shuffled across the whole section and dealt back into the pages'
   word counts (`Random("615 flat <L>")`). Passes if (p) and (w) medians at 4,000 words are within 10% of each other in
   both sections.

### Rule (at 4,000 words, medians; V = Voynich, M = T595 model, in the same section)

- Gap = V(p) - M(p). Voynich drop = V(p) - V(w). Model move = |M(w) - M(p)| / M(p).
- **Favored** if in both sections Voynich drop >= 40% of Gap and Model move <= 10%.
- **Refuted** if in both sections |V(w) - V(p)| <= 10% of V(p).
- **Undecided** otherwise, including a Voynich drop with a Model move above 10%, or one section favoring and the other not.
- Sizes 1,000 and 8,000, the ranges and the 2,000-word and whole-section points are reported and decide nothing.

### Abstaining

If a control fails, the verdict is control-failed and the Voynich's (w) values are not computed. Anything chosen after
seeing the results is labeled exploratory.
