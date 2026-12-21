## T383a: context rules of overmarks (voynich_20261028/data/ZL3b-n.txt)

Mark slots per class; frame = word with the class's marks removed + slot index. z of I(mark; context | frame) against 300 permutations of marks within (frame, page). O/E: marked tokens in that context over the permutation mean (count z). Classes: plume ch->sh, loop k->t, dloop p->f, bloop ckh->cth, bench gallows->benched gallows. Latin: u->V planted.

| Text | Class | Slots | In mixed frames | Marked rate | z pos | z par | z juncI | z juncM | z next | z crowd | z third | z prime | O/E line-first | O/E line-last | O/E para first line | O/E long line | O/E last third | O/E after a marked slot |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| latin_none | u | 14821 | 11332 | 0.50 | 1.4 | -0.6 | 2.1 | -0.3 | 0.5 | -1.6 | -1.1 | -0.7 | 0.98 (-1.4) | 0.97 (-1.6) | 1.01 (+1.3) | 1.00 (+0.7) | 1.00 (+0.0) | 1.00 (+0.5) |
| latin_pos | u | 14821 | 11311 | 0.43 | 6.0 | -0.1 | -0.7 | 0.1 | -1.5 | -0.4 | 1.3 | 0.1 | 0.97 (-1.8) | 1.15 (+11.0) | 0.97 (-2.4) | 0.98 (-2.0) | 0.99 (-0.9) | 0.99 (-1.3) |
| latin_crowd | u | 14821 | 11432 | 0.55 | 7.5 | 3.6 | -2.2 | 0.4 | 1.3 | 18.0 | -0.8 | 0.2 | 0.89 (-6.4) | 0.90 (-5.1) | 0.91 (-6.0) | 1.11 (+20.7) | 1.05 (+4.8) | 1.03 (+4.5) |
| latin_prime | u | 14821 | 11406 | 0.50 | -0.7 | 0.2 | -0.6 | 1.2 | -0.3 | -0.8 | -0.8 | 34.2 | 1.00 (-0.0) | 0.98 (-0.9) | 1.00 (+0.1) | 1.01 (+1.3) | 0.99 (-0.6) | 1.18 (+32.2) |
| latin_juncM | u | 14821 | 11362 | 0.50 | 0.8 | 0.6 | 0.3 | 13.1 | 1.1 | 0.9 | -0.1 | -1.6 | 0.94 (-3.9) | 1.00 (-0.1) | 1.01 (+1.0) | 1.01 (+2.2) | 1.00 (-0.2) | 0.99 (-1.1) |
| voynich_planted | plume | 14105 | 10627 | 0.30 | 2.5 | 12.1 | 1.6 | 0.3 | 7.0 | -0.0 | 1.2 | 5.3 | 1.05 (+3.0) | 0.97 (-1.0) | 1.17 (+11.1) | 0.94 (-5.3) | 0.85 (-6.4) | 1.09 (+7.6) |
| voynich_AB | plume | 14105 | 10587 | 0.30 | 4.1 | 11.9 | 1.1 | -0.1 | 7.4 | 0.0 | 1.2 | 5.1 | 1.05 (+3.2) | 0.70 (-5.5) | 1.18 (+10.8) | 0.94 (-4.3) | 0.85 (-6.3) | 1.10 (+6.9) |
| voynich_AB | loop | 14089 | 11300 | 0.36 | 3.8 | 5.2 | 2.7 | 2.5 | 0.5 | 0.7 | 1.7 | 6.1 | 0.98 (-0.9) | 1.02 (+1.0) | 1.10 (+6.3) | 0.99 (-1.5) | 1.02 (+1.3) | 1.10 (+10.1) |
| voynich_AB | dloop | 1608 | 668 | 0.21 | -0.7 | -0.5 | 1.0 | 0.0 | 0.8 | 0.1 | 0.7 | -0.6 | 1.00 (+0.0) | 0.95 (-0.7) | 1.01 (+0.5) | 1.09 (+1.1) | 1.16 (+2.2) | 0.95 (-0.9) |
| voynich_AB | bloop | 1713 | 1416 | 0.51 | -0.9 | 0.6 | 2.4 | -0.3 | 0.1 | 2.2 | 1.1 | 0.7 | 1.04 (+0.6) | 1.02 (+0.6) | 1.05 (+1.4) | 1.00 (-0.0) | 1.02 (+0.9) | 1.01 (+0.6) |
| voynich_AB | bench | 17668 | 5900 | 0.11 | 2.9 | -0.4 | 4.4 | 1.1 | 0.5 | -0.3 | -0.5 | 0.8 | 1.04 (+0.7) | 0.98 (-1.2) | 1.02 (+0.9) | 0.98 (-1.6) | 0.98 (-1.4) | 1.00 (-0.2) |
| voynich_A | plume | 5173 | 3485 | 0.26 | 2.8 | 8.4 | -0.8 | -0.2 | 4.4 | -3.0 | -0.2 | 4.4 | 1.07 (+2.5) | 0.91 (-1.2) | 1.18 (+7.0) | 0.94 (-2.6) | 0.87 (-2.1) | 1.14 (+4.7) |
| voynich_A | loop | 3885 | 2705 | 0.41 | 0.2 | 4.2 | -1.1 | 1.1 | -0.7 | 0.0 | 1.3 | 0.0 | 0.98 (-1.5) | 1.01 (+0.4) | 1.13 (+4.4) | 0.96 (-3.2) | 0.96 (-1.6) | 1.04 (+2.7) |
| voynich_A | dloop | 402 | 109 | 0.25 | 0.0 | 0.0 | 0.0 | 0.0 | -0.0 | 0.0 | 0.0 | 0.0 | 1.00 (+0.0) | 1.00 (+0.0) | 1.00 (+0.0) | 1.00 (+0.0) | 1.00 (+0.0) | 1.00 (+0.0) |
| voynich_A | bloop | 866 | 677 | 0.63 | -1.3 | 0.9 | 2.7 | -0.2 | 0.4 | 0.6 | 1.0 | -1.5 | 1.06 (+0.5) | 1.02 (+0.3) | 1.00 (-0.1) | 0.99 (-0.3) | 0.99 (-0.4) | 1.00 (-0.2) |
| voynich_A | bench | 5302 | 1727 | 0.19 | 1.5 | 0.1 | 4.0 | 1.3 | 1.6 | -0.3 | -1.5 | -0.8 | 0.96 (-0.6) | 0.96 (-1.6) | 1.02 (+0.7) | 1.01 (+0.5) | 0.97 (-1.6) | 1.01 (+0.2) |
| voynich_B | plume | 8932 | 6612 | 0.32 | 2.7 | 7.6 | -0.3 | 0.6 | 4.6 | 1.6 | 1.8 | 3.8 | 1.04 (+2.3) | 0.58 (-6.3) | 1.19 (+10.1) | 0.94 (-3.5) | 0.84 (-5.5) | 1.08 (+4.2) |
| voynich_B | loop | 10204 | 8171 | 0.34 | 4.0 | 2.9 | 3.7 | 2.4 | 0.8 | 0.6 | 1.2 | 5.4 | 0.99 (-0.4) | 1.03 (+0.8) | 1.09 (+4.4) | 0.99 (-0.5) | 1.04 (+2.3) | 1.14 (+8.1) |
| voynich_B | dloop | 1206 | 479 | 0.20 | -0.7 | -0.5 | 1.2 | -0.1 | 0.7 | 0.3 | 0.7 | -0.6 | nan (+0.0) | 0.91 (-0.8) | 1.01 (+0.5) | 1.13 (+1.4) | 1.21 (+2.1) | 0.94 (-0.8) |
| voynich_B | bloop | 847 | 692 | 0.38 | 0.9 | 0.7 | 0.0 | -0.5 | 0.1 | 2.2 | -0.6 | 2.6 | 1.00 (+0.0) | 1.04 (+0.4) | 1.13 (+1.4) | 1.01 (+0.5) | 1.05 (+1.0) | 1.08 (+1.0) |
| voynich_B | bench | 12366 | 3432 | 0.08 | 3.3 | 0.4 | 1.8 | -0.4 | -0.6 | 0.1 | -0.3 | 1.9 | 1.16 (+2.0) | 1.01 (+0.2) | 1.03 (+0.9) | 0.96 (-2.7) | 0.98 (-0.8) | 0.97 (-0.6) |

- Controls: {'neg': True, 'pos': True, 'crowd': True, 'prime': True, 'juncM': True, 'voynich_plant': False}
- Rule, fixed before the run: a context governs a class if its z >= 5 in both transcriptions (Voynich A+B). Controls pass if unmarked-rule Latin has no z >= 5, each planted Latin rule is caught by its own context at z >= 5, and the planted Voynich line-final plume is caught by pos at z >= 5. juncI is expected from the known junction (first glyph set by the previous word) and does not count as a rule of the mark. Abbreviation sign: pos passes with line-last O/E > 1 and count z >= 5, and crowd or third passes with the mark rising in long lines or the last third. The cross-transcription verdict is in t383a.md.
