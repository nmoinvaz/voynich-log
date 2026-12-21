# T468 plan: is the plaintext a Latin book of conjurations?

Fixed before any trait was scored. Issue #84.

## Hypothesis
The scribe has a book of conjurations on the desk: formulas repeated with small changes, litanies of names, strings of strange
words. He copies it word by word and writes each word in his own signs, possibly in shorthand. The repetition with variation
would then give the Voynich its near-copies of neighbouring words.

## Texts
Cleaned to Latin words only (`scripts/t468_clean.py`, report in `clean.md`, sources in `sources.md`).

| Key | Text | Role |
|---|---|---|
| Grimoire | Heptameron (1559) followed by Ars notoria | the spell-book text; the verdict rests on it |
| Notoria, Heptameron | the two halves alone | two independent conjuration texts, agreement control |
| Agrippa | De occulta philosophia (1533) | second independent magic text, mostly exposition |
| Pliny, Bible | as in T448 | negatives |

An OCR exorcism manual is scored only as a descriptive line, if it passes cleanliness: OCR errors make one-off variants and new
types by themselves, so it can't carry a verdict.

## Scoring
Plain and heavy (`abbreviate(w, True)`), poured into the Voynich A and B layouts with `scorecard.wrap_into` as T448 does,
scored with the 12 traits of `t448_abbreviated_latin.measures` (same seed).
The version that counts is the one with fewer misses in A, tie going to heavy. The same choice is made for every text,
Pliny included, and that version is used in B too.

## Controls
1. Pliny reproduces T448: A plain 9 missed, heavy 8; B plain 10, heavy 8. Else control-failed, stop.
2. Agreement: Notoria and Heptameron (counting version) match each other within the scorecard band on at least 9 of 12 traits,
   in both layouts.

## Rule
- Supported: Grimoire misses at least 2 fewer traits than Pliny in both A and B, and control 2 passes.
- Refuted: Grimoire misses no fewer than Pliny in both A and B, and none of Agrippa, Notoria or Heptameron misses 2 fewer
  than Pliny in both.
- Otherwise undecided.

Abstain (control-failed) if control 1 fails.

## Descriptive, not in the count
- Near-repeat excess and one-edit share: the Grimoire "beats Pliny on the mechanism" if it is higher than Pliny on both, in both
  layouts.
- T456 gates (edge MI, singleton share), h2 (T460, no verdict: not EVA), lag 1 and lag 2 word-repeat ratios, junction z and
  same-glyph O/E.
- Traits missed by Pliny cut to the Grimoire's word count, since short texts fill only part of a layout.

## Exploratory, after the verdict
Litany and *voces magicae* passages alone, picked by rule: stretches of the magic texts where at least half the words of a
20-word window are in neither the Latin Bible nor Pliny.
