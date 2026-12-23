# T932 plan (#535): do longer Voynich words have shorter inner syllables?

Committed with the script before the manuscript's b is computed.

Hypothesis: Voynich words with more syllables have shorter inner syllables, as natural words do (Menzerath's law).

## Statistic

- Word types. Vowels by Sukhotin on the text's own types (adjacent identical symbols ignored; ties to the first symbol in sorted order; stop at a score of 0 or less).
- A syllable is each run of vowels with the consonants before it. Trailing consonants join the last syllable.
- Types with 3 or more syllables. x = syllable count (3, 4, 5 or more); y = mean length of the syllables that are neither first nor last, in units.
- b = least-squares slope of y on x. se = heteroskedasticity-robust (HC0).

## Manuscript

- ZL3b and IT2a, P loci of pages with a Currier language (A or B), drawing gaps and commas as word spaces, words matching `[a-z]+` (the T918 reader, which also set the filed margins). Ten pages with P loci and no language tag are left out. fRos is in (ZL3b only).
- Four variants: each reading with units `ch`, `sh` and single letters (eva); and again with every run of `e` or of `i` also one unit (runs). The pilot's runs counts also joined benched gallows; this follows the filed wording and does not.

## Calls, per variant

- natural-like: b >= -.165 and b + 2se < 0.
- off-natural: b + 2se < -.165 (beyond every Bible), or b - 2se > 0.
- neither: anything else.

## Verdict

- control-failed: a gate fails.
- supported: all four variants natural-like.
- refuted: all four variants off-natural (either side).
- undecided: anything else.

## Gate

Each control is redrawn 300 times: types resampled with replacement, per syllable count, to ZL3b eva's number of types with 3, 4 and 5 or more syllables. A group the control lacks adds nothing. Rates are the mean over the control's stretches. Controls use the eva units.

| Row | Text | Must pass |
|---|---|---|
| Bibles | 19 languages, 23,039 words at offsets 0 and .4 of each that fits | natural-like >= 65% and off-natural <= 5% |
| Naibbe | up to 23,039 words at offsets 0 and .4; the text has 34,809, so the second stretch has 20,886, as in the pilot | off-natural >= 95% |
| chain 1 | order-1 glyph chain on the first 23,039 Latin Bible words | natural-like <= 10% |

Beside the gate, no pass or fail: Timm's 20 texts, and chains of order 2 and 3 on the same Latin words.

## Beside the verdict

- An order-2 glyph chain trained on the Voynich words of each variant, as many tokens as the reading, 20 chains: mean and range of b.
- A and B apart, each with its own Sukhotin vowels.
- fRos left out.

## Randomness

Seed `Random(f'932:{label}')` for every draw and chain.
