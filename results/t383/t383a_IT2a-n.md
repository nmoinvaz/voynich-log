## T383a: context rules of overmarks (voynich_20261028/data/IT2a-n.txt)

Mark slots per class; frame = word with the class's marks removed + slot index. z of I(mark; context | frame) against 300 permutations of marks within (frame, page). O/E: marked tokens in that context over the permutation mean (count z). Classes: plume ch->sh, loop k->t, dloop p->f, bloop ckh->cth, bench gallows->benched gallows. Latin: u->V planted.

| Text | Class | Slots | In mixed frames | Marked rate | z pos | z par | z juncI | z juncM | z next | z crowd | z third | z prime | O/E line-first | O/E line-last | O/E para first line | O/E long line | O/E last third | O/E after a marked slot |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| latin_none | u | 14668 | 11207 | 0.50 | 1.3 | -2.0 | 0.5 | -1.0 | 0.5 | -0.1 | 0.2 | 1.2 | 1.00 (+0.3) | 1.02 (+0.8) | 1.02 (+1.6) | 0.99 (-1.8) | 0.97 (-2.3) | 1.00 (+0.4) |
| latin_pos | u | 14668 | 11213 | 0.43 | 7.2 | 1.9 | 0.5 | -0.9 | -0.7 | -2.9 | 1.0 | 1.0 | 1.00 (-0.2) | 1.12 (+10.1) | 0.98 (-1.2) | 0.98 (-2.0) | 0.98 (-1.1) | 1.00 (-0.2) |
| latin_crowd | u | 14668 | 11225 | 0.55 | 5.2 | 6.9 | -1.2 | -0.7 | -0.8 | 14.5 | -0.6 | 1.7 | 0.94 (-3.3) | 0.91 (-4.4) | 0.89 (-7.7) | 1.10 (+19.5) | 1.05 (+5.2) | 1.03 (+5.1) |
| latin_prime | u | 14668 | 11315 | 0.49 | -0.6 | 1.5 | 0.9 | 0.6 | 1.5 | 1.6 | 0.5 | 36.0 | 1.00 (-0.0) | 0.98 (-0.9) | 1.00 (-0.3) | 0.99 (-1.0) | 1.00 (-0.2) | 1.16 (+29.4) |
| latin_juncM | u | 14668 | 11243 | 0.49 | 1.1 | -1.2 | 0.3 | 10.3 | -0.4 | 2.1 | -2.2 | -0.3 | 0.95 (-2.7) | 0.99 (-0.5) | 1.00 (+0.3) | 1.02 (+2.4) | 1.02 (+2.0) | 1.00 (-0.4) |
| voynich_planted | plume | 14178 | 10624 | 0.30 | 2.7 | 11.7 | 0.8 | -0.1 | 6.8 | -0.6 | 1.0 | 5.4 | 1.04 (+2.6) | 0.93 (-2.0) | 1.17 (+10.3) | 0.95 (-4.1) | 0.84 (-6.8) | 1.09 (+6.0) |
| voynich_AB | plume | 14178 | 10567 | 0.30 | 3.5 | 12.8 | 0.6 | -0.0 | 7.3 | -0.4 | 1.4 | 5.9 | 1.04 (+3.0) | 0.70 (-5.9) | 1.17 (+10.7) | 0.95 (-3.6) | 0.85 (-5.9) | 1.09 (+6.7) |
| voynich_AB | loop | 14136 | 11305 | 0.36 | 2.9 | 4.2 | 1.8 | 2.0 | 1.7 | -0.0 | 0.8 | 5.6 | 0.99 (-0.9) | 1.00 (+0.1) | 1.08 (+4.7) | 0.99 (-0.8) | 1.03 (+2.1) | 1.09 (+9.3) |
| voynich_AB | dloop | 1632 | 681 | 0.22 | -0.9 | -1.6 | 1.0 | 0.6 | 1.1 | 1.3 | 2.1 | -0.4 | 1.00 (+0.0) | 0.90 (-1.1) | 1.01 (+0.6) | 1.05 (+0.9) | 1.19 (+2.4) | 0.92 (-1.1) |
| voynich_AB | bloop | 1764 | 1453 | 0.51 | -0.7 | 0.6 | 1.6 | -0.5 | -0.3 | 1.4 | 1.5 | 1.4 | 1.01 (+0.2) | 1.01 (+0.2) | 1.05 (+1.4) | 1.00 (+0.1) | 1.02 (+0.9) | 1.01 (+0.6) |
| voynich_AB | bench | 17798 | 6023 | 0.11 | 3.4 | -0.8 | 4.5 | 2.0 | 0.4 | 1.1 | 0.7 | 1.3 | 1.05 (+0.9) | 0.99 (-0.4) | 1.01 (+0.6) | 0.98 (-1.7) | 0.98 (-1.4) | 0.99 (-0.8) |
| voynich_A | plume | 5206 | 3465 | 0.26 | 1.5 | 7.9 | -0.8 | 1.1 | 3.9 | -1.4 | -1.4 | 5.6 | 1.06 (+2.1) | 0.95 (-0.7) | 1.14 (+5.6) | 0.95 (-2.3) | 0.88 (-2.1) | 1.15 (+5.5) |
| voynich_A | loop | 3896 | 2679 | 0.41 | 0.0 | 3.5 | -0.4 | 0.5 | -1.2 | 0.3 | -0.8 | -1.2 | 0.98 (-0.9) | 0.99 (-0.2) | 1.11 (+3.7) | 0.96 (-2.3) | 0.98 (-0.8) | 1.02 (+1.7) |
| voynich_A | dloop | 408 | 103 | 0.26 | 0.0 | 0.0 | 0.0 | 0.0 | 0.1 | 0.0 | 0.0 | 0.0 | - | 1.00 (+0.0) | 1.00 (+0.0) | 1.00 (+0.0) | 1.00 (+0.0) | 1.00 (+0.0) |
| voynich_A | bloop | 904 | 700 | 0.63 | -1.6 | 1.0 | 1.2 | 0.1 | 1.7 | 1.4 | 1.6 | -0.5 | 1.02 (+0.2) | 1.01 (+0.3) | 1.00 (-0.1) | 1.00 (-0.3) | 1.00 (+0.2) | 1.00 (-0.2) |
| voynich_A | bench | 5364 | 1798 | 0.20 | 1.6 | -0.5 | 3.4 | 0.9 | 1.5 | 0.6 | -1.4 | -1.0 | 0.97 (-0.4) | 0.98 (-0.9) | 1.02 (+0.7) | 1.00 (-0.4) | 0.97 (-1.1) | 0.99 (-0.7) |
| voynich_B | plume | 8972 | 6604 | 0.32 | 2.7 | 7.8 | -0.4 | -0.0 | 5.5 | 0.2 | 2.2 | 3.3 | 1.04 (+2.3) | 0.57 (-6.0) | 1.20 (+9.2) | 0.95 (-2.9) | 0.84 (-6.3) | 1.07 (+3.6) |
| voynich_B | loop | 10240 | 8159 | 0.34 | 3.9 | 2.8 | 3.1 | 1.5 | 2.0 | 0.1 | 1.0 | 5.8 | 0.99 (-0.5) | 1.01 (+0.3) | 1.08 (+3.9) | 1.00 (+0.2) | 1.05 (+2.4) | 1.13 (+7.9) |
| voynich_B | dloop | 1224 | 488 | 0.20 | -0.9 | -1.3 | 1.3 | 0.6 | 1.5 | 1.3 | 1.7 | -0.2 | 1.02 (+0.1) | 0.81 (-1.1) | 1.01 (+0.6) | 1.07 (+0.8) | 1.27 (+2.2) | 0.90 (-1.2) |
| voynich_B | bloop | 860 | 702 | 0.38 | 1.8 | -0.4 | 0.0 | -0.5 | -1.2 | 1.1 | -0.4 | 2.6 | 1.00 (+0.0) | 1.02 (+0.2) | 1.14 (+1.6) | 1.01 (+0.4) | 1.05 (+1.2) | 1.08 (+1.1) |
| voynich_B | bench | 12434 | 3484 | 0.08 | 3.8 | 0.6 | 1.8 | 0.6 | -0.5 | 0.6 | 1.0 | 1.4 | 1.22 (+2.2) | 1.02 (+0.4) | 1.01 (+0.2) | 0.97 (-2.1) | 0.98 (-1.2) | 0.98 (-0.4) |

- Controls: {'neg': True, 'pos': True, 'crowd': True, 'prime': True, 'juncM': True, 'voynich_plant': False}
- Rule, fixed before the run: a context governs a class if its z >= 5 in both transcriptions (Voynich A+B). Controls pass if unmarked-rule Latin has no z >= 5, each planted Latin rule is caught by its own context at z >= 5, and the planted Voynich line-final plume is caught by pos at z >= 5. juncI is expected from the known junction (first glyph set by the previous word) and does not count as a rule of the mark. Abbreviation sign: pos passes with line-last O/E > 1 and count z >= 5, and crowd or third passes with the mark rising in long lines or the last third. The cross-transcription verdict is in t383a.md.
