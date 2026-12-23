# T1536 plan: recount of T046 and T047

Written before any count.

## Read before writing this

- results/t046_047.md, the T046 and T047 rows of tasks.csv, F052 and F053, issue #1139.
- scripts/compare8.py, scripts/slot_types.py, results/compare8_cache.json.
- The modules those two import, for the definitions of the eight measures: numeral_tables.py,
  repeat_screen.py, song_check.py, neume_test.py, chord_order.py.
- Line 1 (the one-line docstring) of scripts/t046_047_mono.py. Nothing else of it.

## Texts

Ten rows: Thai-tok, Burmese, Paite, Chinantec-NT, Ewe-NT, Maori, Cherokee-NT, Vietnamese-tok,
Vietnamese with tones dropped, Vietnamese with all marks dropped. Plus the Vietnamese reference row
and the two Voynich rows.

## Parse

1. Read dl/bible/NAME.xml as UTF-8. Take the text of each seg element in file order.
2. Unescape entities, lowercase, normalize: NFD for Vietnamese and Vietnamese-tok, NFC otherwise.
3. A word is a maximal run of characters of Unicode category L or M. A symbol is one character.
4. Keep the first 20,000 non-empty words.
5. Tones dropped: from the NFD words delete U+0300, U+0301, U+0303, U+0309, U+0323.
   All marks dropped: delete every category M character. The letter d with stroke stays.

## Measures

My own code (scripts/t1536_recount.py), following the library's definitions: pair order and two-way
pairs over symbols of at least 0.5% share; place info; next-symbol bits; symbols per unit; top-5
symbol share; next word repeats (lag 1, pages of 300 words); next word one-off (pages of 300, five
random partners per word, Python random seed 0).

Voynich and reference values come from the cache. Control: the same code must reproduce the cached
Vietnamese, Latin and Hindi values to 1e-12, and the Voynich A and B values from ZL3b-n.txt with
letters inside {...} deleted. The values with those letters kept are reported beside them.

## Scoring

Tolerance per measure = 15% of the spread over the 14 cached references. A text agrees if inside the
Voynich A-B range widened by it.

## Tolerances of this recount

| value | tolerance |
|---|---|
| shares (pair order, place info, two-way, top-5) | equal as printed, whole percent |
| next-symbol bits, symbols per unit, next word repeats | equal as printed, two decimals |
| next word one-off (drawn) | 4 * sqrt(2) * SD + 0.005; SD = spread of my value over seeds 0-199, used for both runs |
| scores n/8 and each pass or fail mark | exact |
| ranges and counts quoted in F052 and F053 | equal as printed |

## Deciding rows

All of these decide:
- every cell of the Voynich A, Voynich B, eight T046, two T047 and Vietnamese reference rows of
  results/t046_047.md, including scores and fail marks;
- every number in F052 and F053;
- the calls: no text reaches 7/8 (near) or 8/8 (match), so T046 and T047 are both refuted; no T046
  text scores above Vietnamese; the Timm control reaches at least 7/8.

Not deciding: Voynich with braced letters kept, Chinese-tok (named in the T046 row "as available",
absent from the report; computed as exploratory), other seeds.

## Rule

supported if every deciding value matches and the calls follow; refuted if one fails, with the
concrete case; undecided if a check cannot run.

## Runs

One process, nice -n 10, python3.14 -B -s. Two runs with PYTHONHASHSEED 0 and 1, then 2, 3, 4,
compared with cmp.
