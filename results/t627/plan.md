# T627 plan: a remainder test that can see an o mark (written before any run)

## Hypothesis

A 15th-century scribe who sets a mark before a name writes one `o` in front of a word that exists. Then deleting the first
`o` of a label word leaves an established word more often than deleting it from a running-text o-word of the same length.
T613 could not test this: an `o` on an ordinary word lands at the token baseline (82% of running tokens recur), and a 30%
plant was found 15 of 20. No label value was read there. This test makes "word" stricter, so the plant has room above the
baseline.

## Change from T613 (only this)

Remainder (the word without its first glyph) is *established* when it has >= 3 glyphs and occurs >= 5 times in running text.
Everything else is imported from `t613_label_o` unchanged: T599 loci (`load`), T604 pools (`pools`, `Pool`), sets (all label
o-word tokens; label o one-off types), length-matched cells (`cell`, class x length bin 2..9), Binomial null (`draws`, `score`),
decision labels (`klass`), plant rule (only words whose `o`+word is not a running-text word). o-words with a remainder under 3
glyphs stay in both sets and count as not found, in the label set and in the null alike.
- Tokens: found = pool count of the remainder >= 5 (whole pool).
- One-offs: found = pool count minus the sample's count of the remainder >= 5.

## Strongest alternative

Label o-words are ordinary o-words (rare or long) whose remainders are no more often established words than those of
running-text o-words of the same length. Or the `o` is part of the word, so the remainder need not be a word.

## Order of work

1. Power: plant `o` on 30% of a 964-token running sample, 20 trials (`Random(627)` family), both sets scored against the null,
   detected = p < .01. Needs >= 18 of 20 for both. If not: sweep the plant share 35% to 100% in steps of 5%, report the smallest
   share detected in >= 18 of 20 for both sets, and stop. No label word is tested for found/not found before this passes.
2. Calibration (run as a control even if power fails, no label values involved): 1,000 checks per set, p < .05 in 2-8%.
   Tokens: halves of the running o-word tokens. One-offs: fresh 964-token samples.
3. Only if both controls pass: score the labels, `o` row decides; rows ok/ot/op/of/other and the class-matched `o` row are
   exploratory.

## Rule (fixed)

Per set, `o` row, difference = label share minus null median, p = (1 + draws >= label share)/1,001 (one-sided).
- Favored: difference >= .10 and p < .01 in both sets.
- Refuted: |difference| <= .05 in both sets.
- Undecided: anything else, including labels below the null by more than .05.
- Control failure: control-failed, labels not scored.
Draws: 1,000 per score, `Random(627)`.

## Limits

- Short remainders can never be found, so o-words of 2-3 glyphs add zeros to both sides and dilute the difference.
- A label has no known referent. Nothing here says what a label names.
- Label one-offs and tokens overlap (one-offs are a subset of types of the tokens), so the two sets are not independent.
