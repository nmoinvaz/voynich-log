# T1534 plan: recount of T042

Written before any count.

## Inputs

- `results/t042.md`, T042's row, F042.
- `scripts/compare8.py`, `scripts/slot_types.py`, `results/compare8_cache.json`. `compare8` is imported and
  called; the modules it imports in turn are run but not read.
- `dl/bible/{Latin,Italian,German}.xml`.

Not read: `scripts/t042_syllables.py`, T042's logs. They stay closed until the blind counts are pushed.
An earlier task's notes say this runner read `scripts/t101_104.py`, and T103's row says that code uses
T042's syllabifier. Nothing of it is recalled here.

## Parse steps

1. Words: `slot_types.bible(name)` (lowercased NFC letters and marks, per `<seg>`, up to about 60,000 words).
2. Syllables (own rule, because T042's is not stated):
   - A vowel is a letter whose NFD base is `a e i o u y`, or `æ`, `œ`.
   - A nucleus is a maximal run of vowels. A word with no nucleus is one syllable.
   - `ch ph th sch gn` count as one consonant.
   - One consonant between nuclei starts the next syllable.
   - With two or more, a final `b c d f g p t` + `l r` pair starts the next syllable; otherwise the last
     consonant does.
   - Leading consonants join the first syllable, trailing ones the last.
3. Units: each syllable is one unit, in text order, no verse or line breaks.
4. Measures: `compare8.score(units)`; the library's own caps apply.
5. Voynich A, Voynich B, Vietnamese and Timm: cached values; agreement by `compare8.agrees`.

After the blind counts are pushed, T042's code is read. Each step this plan left open or got wrong goes in
`unstated.csv`, and the reviewed code's convention is rebuilt in our own script and judged.

## Tolerances

- Every measure: the value formatted by `compare8.fmt` must equal the printed one (whole percent for pair
  order, place info, two-way pairs, top-5 share; two decimals for the rest).
- Scores and pass/fail marks: exact.
- F042's ranges: the minimum and maximum over the named rows, rounded to the printed digits, exact.
- A value that misses is checked for a random draw in the library. A drawn value passes within 4 standard
  errors of the difference plus half the last printed digit.

## Deciding rows

1. The eight values, marks and score of the Latin, Italian and German rows.
2. F042's numbers: signs 2.3 to 3.0 against 4.1 to 4.6; two-way 36 to 51% against 13 to 20%; repeats 0.15
   to 0.26 against 1.25; scores 1, 3, 2; Vietnamese 5; Timm 7.
3. The Voynich A, Voynich B, Vietnamese and Timm rows against the cache.
4. The call: no syllabified text reaches 7/8 (near) or 8/8 (match).

Reported, not deciding: the example `prin-ci-pio crea-vit ter-ram spi-ri-tus` and any wording slip.

## Verdict

supported if every deciding value matches and the call follows; refuted if one fails, with a concrete case;
undecided if a check cannot run.
