# T613 plan: does the scribe mark a label with o? (written before any scoring)

## Hypothesis

A 15th-century scribe who sets a mark before a name writes one `o` in front of an ordinary word. Label one-offs begin with
`o` 51.8% of the time, running-text one-offs 20.6% (F684). If the `o` is a separate stroke put in front of a word that
exists, deleting the first `o` of a label word leaves a word seen in running text more often than deleting it from a
running-text o-word of the same length.

## Strongest alternative

Label o-words are ordinary o-words that happen to be rare or long: the same `o` openings (`ok`, `ot`, `ol`...) that
running text has, with remainders that are no more often words. Then the remainder-found share of labels sits at the
length-matched running-text value. Either outcome can show: both sets are in hand, the null is a sampling distribution.
The alternative also covers "o is part of the word": a remainder like `kol` after `okol` need not be a word.

## Sets (T599's loci, T604's pools, imported unchanged)

- `t599_name_syllables.load`, `pools`: ZL3b, text loci only. Labels = `L*` loci with every word readable (964 tokens).
  Running text = `P*` words (32,280 tokens), the pool. Words are glyph tuples (`vx.glyphs`, T448 tokenization).
- An o-word is a word whose first glyph is `o` and which has at least two glyphs (the remainder is not empty).
- Remainder: the word without its first glyph. Found: the remainder is a word type seen in running text (T379's check, with
  the whole word as the unit).
- Class by the second glyph: `ok`, `ot`, `op`, `of`, `other` (everything else, including `ol`, `or`, `od`, `oe`).
- **All labels**: every label token that is an o-word. **One-offs**: label word types seen once among the label tokens
  that are o-words (T604's one-offs).

## Null (length matched)

Each set word falls in a cell (class, length), length binned 2..9 (9 = 9 or more, T599's bins). Cell rates come from
running-text o-words:

- All labels: every o-word token in running text. Found = remainder type has count >= 1 in the pool.
- One-offs: 1,000 samples of 964 running-text tokens without replacement (T604's design), the o-word one-off types of each
  sample, pooled over the samples. Found = remainder count in the pool minus that sample >= 1.

A null draw gives each set word a random running-text word of its own cell (with replacement) and counts the found share,
so it is Binomial(k, rate) per cell, summed; 1,000 draws, `Random(613)` (`random.binomialvariate`). If a cell has no
running-text word, the class's rate over all lengths is used. The `o` row matches on length only (all classes pooled per
length), as the rule says. Per-prefix rows match on length within the class.

p = (1 + draws with share >= label share) / 1,001 (one-sided, upper). Difference = label share minus null median.

## Rule (from the issue)

Per set (all labels; one-offs), `o` row:

- **Favored**: difference >= .10 and p < .01.
- **Refuted**: |difference| <= .05.
- **Undecided**: anything else (including labels lower by more than .05).

Overall verdict: favored if both sets are favored; refuted if both are refuted; otherwise undecided. Control failure
gives control-failed and no label scoring. The rows for ok, ot, op, of and other are reported with the same labels but are
not part of the verdict.

## Controls (run first, output kept whether they pass or not)

1. **Calibration**, 1,000 checks each, p < .05 must occur in 2-8% (20 to 80):
   - Tokens: shuffle the running-text o-word tokens (`Random(6131)`), split in halves. The scored set is 513 tokens
     (the label set's size) drawn from half A. The null is built from half B's rates. Found uses the whole pool.
   - One-offs: fresh 964-token running samples (`Random(6132)`); the scored set is the sample's o-word one-off types
     (found against the pool minus the sample); null rates from the 1,000 `Random(613)` samples.
2. **Planted**, 20 trials (`Random(6133 + i)`): a 964-token running sample; 30% of its tokens (random, only words whose
   `o` + word is not a running-text word, so the planted words are not already words) get `o` prefixed. Both sets
   (o-word tokens; o-word one-off types of the sample) are scored against the null. Found uses the pool minus the sample.
   Detected = p < .01. Must be detected in >= 18 of 20 for each set.

If a control fails, I report it and score no label set.

## Not decided now (exploratory if run)

- Matching class as well as length for the `o` row (the o-class mix of labels differs from running text).
- Section- or hand-matched null; labels sit in sections that have little running text (T604).
- Whether the remainder is found as a first word, or at a frequency floor.

## Limits

- A remainder that is a word is weak evidence of a lead-in: short remainders (`l`, `r`, `y`) are words nearly always.
  Length matching handles part of that; the `o` of a longer label word has more ways to leave a non-word.
- A label has no known referent. Nothing here says what a label names.

## Added before scoring (seeds only)

Null draws inside the controls use `Random(6130)`. Planted trials score the `o` row only.
