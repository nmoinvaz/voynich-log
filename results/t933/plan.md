# T933 plan (#536): do longer Voynich words have shorter inner syllables? (redesign of T932)

Committed with the script and the gate results before the manuscript's b is computed.

Hypothesis: Voynich words with more syllables have shorter inner syllables, as natural words do (Menzerath's law).

## Statistic

- Word types. A syllable is each run of vowels with the consonants before it. Trailing consonants join the last syllable.
- Types with 3 or more syllables. x = syllable count (3, 4, 5 or more); y = mean length of the syllables that are neither first nor last, in units.
- b = least-squares slope of y on x. se = heteroskedasticity-robust (HC0).

## Vowels

One rule. Vowels are Sukhotin's set on the text's own types in eva units (`ch`, `sh` and single letters), as for every control. The runs variant reuses that set: a run of `e` is a vowel if `e` is, a run of `i` if `i` is; `ch` and `sh` keep their eva class. So both unit variants of a reading have the same types, syllable boundaries and type counts, and differ only in syllable lengths.

## Manuscript

- ZL3b and IT2a, P loci of pages with a Currier language (A or B), drawing gaps and commas as word spaces, words matching `[a-z]+` (the T932 reader). fRos is in (ZL3b only).
- Four variants: each reading in eva units, and in runs units (every run of `e` or of `i` also one unit).

## Calls, per variant

- natural-like: b >= -.165 and b + 2se < 0.
- off-natural: b + 2se < -.165, or b - 2se > 0.
- neither: anything else.

## Verdict

- control-failed: a gate fails.
- supported: all four variants natural-like.
- refuted: all four variants off-natural (either side).
- undecided: anything else.

## Gate

Each control text is redrawn 300 times: types resampled with replacement, per syllable count, to ZL3b eva's number of types with 3, 4 and 5 or more syllables. A group a text lacks adds nothing. A row's rates are the mean over its texts. Controls use eva units.

| Row | Texts | Must pass |
|---|---|---|
| Bibles | 19 languages, 23,039 words at offsets 0 and .4 of each that fits | natural-like >= 65% and off-natural <= 5% |
| Naibbe | offsets 0 and .4; the second stretch runs to the end of the text (20,886 words) | off-natural >= 95% |
| chain 1 | 20 order-1 glyph chain texts on the first 23,039 Latin Bible words, seeds `chain1:0` to `chain1:19` | natural-like <= 10% |

Beside the gate, no pass or fail: 20 texts each of order-2 and order-3 chains on the same words.

## Beside the verdict

- An order-2 glyph chain on each reading's Voynich words in eva units, as many words as the reading, 20 chains, each measured in both unit variants with vowels from its own eva types.
- A and B apart, and fRos left out, each with vowels from its own eva types.

## Randomness

Seed `Random(f'933:{label}')` for every draw and chain.

## Known before filing

From the manuscript: type counts per syllable count and vowel sets. No b. The vowel rule was chosen after seeing that per-variant sets differed (T932). From controls: the gate rows passed in a pilot with other seeds.
