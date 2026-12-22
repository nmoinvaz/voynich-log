# T599 plan: rare names spelled out of syllable codes (written before measuring)

## Hypothesis

A cipher clerk has a nomenclator on his desk. A common word he copies as its code. A rare word (a plant or star name) has no
code, so he looks up its syllables and writes their codes, which are themselves common codewords. If he leaves no space between
two such codes, the result is a one-off word that cuts into two common words. Such words should then gather where names sit:
labels and the first word of herbal pages.

## Text and words

ZL3b (the archive's copy), parsed as `t464_lib.load`: commas join, `<->` splits, words are cut into glyphs by `vx.glyphs`.
A cut is allowed only between glyphs.

- **Running text**: words of paragraph loci (`P*`). Words with a character outside a-z are dropped one by one.
- **Labels**: words of label loci (`L*`), as T464: a locus with any unreadable character is dropped whole. Text loci only; no
  referent is inferred.
- **Herbal first words**: for each page with `$I=H`, the first word of its first paragraph locus in file order (lowest line with
  type `P*`). A page whose first word is unreadable is dropped.

## J

For a set of word tokens: its one-off types are the types seen once in the set. J is the share of them that cut into two words,
each seen 5 or more times in the pool text outside the set (at least one cut).

## Pool and null

- Labels: **pooled**, all running text. Labels come largely from $I sections with little or no paragraph text (zodiac,
  astronomical, cosmological), so a per-section common-word list cannot be built for them.
- Herbal first words: **section H** running text, without the first-word tokens. All the words come from that section, which has
  enough text of its own.
- Null: 1,000 random samples (without replacement) of the pool, same token count as the set, `Random(599)` (one stream per set).
  Commonness for a sample is counted on the pool minus the sample.
- p = (1 + samples with J >= set's J) / 1,001. Report the null median and 2.5-97.5% range.
- Running text is the third set: it is the null itself. Its whole-text J (commonness counted on itself) is given for reference
  only.

## Controls, run first

1. **Planted**: 50% of the label one-off types (`Random(5990)`) are replaced by the join of two common words, each drawn uniformly
   from the pool's common types; a join already in the set is redrawn. J must exceed the null with p < .01.
2. **Calibration**: 200 fresh samples of pool words (`Random(5991)`), scored against the null, at both set sizes. p < .05 must
   occur in 2% to 8% (4 to 16 of 200) at each size.

If a control fails, I report it and stop: the sets are not scored.

## Rule (from the issue)

- **Favored**: labels' J exceeds the null at p < .01 and is >= 1.5x the null median, and herbal first words exceed at p < .05.
- **Refuted**: labels' J is at or below the null median.
- **Undecided**: otherwise.

Abstention: control failure as above. No other exclusions after seeing the numbers.

## Reported, not part of the verdict

- Part lengths (glyphs) against the mean length of common words. One cut per word: the one whose rarer part is most common,
  leftmost on ties. The 15 commonest parts under that cut.
- Label one-offs that join two common words, with folio and locus.
- Sensitivity checks, fixed now: (a) a null whose one-offs match the set's one-off lengths (J reweighted by glyph length);
  (b) J over only the set one-offs absent from the pool; (c) commas splitting words instead of joining.
