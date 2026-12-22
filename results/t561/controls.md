## T561 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

0. Final set from 22,996 Voynich B words: b g l m n r u y (as planned).
1. c 0 against T546 B seed 680: lines byte-identical, layout byte-identical; reader 99.2912%, T546's 99.2912%.
2. c 1 against T547's own place on the T546 base, B seed 630: lines byte-identical, layout byte-identical; words over two half-units: 0.
2. c 1 against T547's own place on the T546 base, B seed 680: lines byte-identical, layout byte-identical; words over two half-units: 0.
3. c 1, glyph rule off (.85, .1), against T547 B seed 690: lines byte-identical, layout byte-identical.
4. Expected written words at c 1, this script 1050.000000, T547's words_expected 1050.000000.
5. T518 classifier controls:
   - 1. Zattera's concordance, eight cells equal to the published counts: True (pass)
   - 2. T463's ZL3b regular shares (tokens/types): A 80.1/49.0, B 84.7/49.1 (pass)
   - 3. Shuffled floor: 28.5% against 86.6% (pass)
   T529 ratio on the Voynich: A 0.95, B 1.09 (pass)
   Adjacent pairs joining regular, Voynich: A 8.2%, B 6.8% (pass)
6. Reader on B seed 630 at c 0.95: 99.51% (pass).
6. Reader on B seed 630 at c 0.85: 99.48% (pass).
6. Reader on B seed 630 at c 0.7: 99.48% (pass).

| Kind | Section | c | Seed | Recovered | Lines read with skips | Shared | Edges changed | Written words | Forced after a part | Forced before a whole word | Pairs split |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| grid | B | 0.95 | 480 | 99.37% | 0 | 0 | 0 | 23,067 | 2,141 | 276 | 2,986 |
| grid | B | 0.95 | 481 | 99.36% | 0 | 0 | 0 | 23,071 | 2,136 | 248 | 3,032 |
| grid | B | 0.95 | 482 | 99.46% | 0 | 0 | 0 | 23,074 | 2,380 | 264 | 3,073 |
| grid | B | 0.85 | 480 | 99.35% | 0 | 0 | 0 | 23,062 | 1,963 | 240 | 2,943 |
| grid | B | 0.85 | 481 | 99.33% | 0 | 0 | 0 | 23,060 | 2,001 | 235 | 3,025 |
| grid | B | 0.85 | 482 | 99.50% | 0 | 0 | 0 | 23,064 | 2,179 | 241 | 3,042 |
| grid | B | 0.7 | 480 | 99.38% | 0 | 0 | 0 | 23,054 | 1,766 | 200 | 3,109 |
| grid | B | 0.7 | 481 | 99.32% | 0 | 0 | 0 | 23,074 | 1,809 | 181 | 3,137 |
| grid | B | 0.7 | 482 | 99.44% | 0 | 0 | 0 | 23,066 | 1,929 | 200 | 3,164 |
