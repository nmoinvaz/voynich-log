# T773 plan (exploratory): is the line-above reuse plain clustering by running word distance?

Fixed before any observed reuse. Issue #376. Script `scripts/t773_distance.py`, run through `scripts/t773_run.sh`. Hypothesis and rule are the issue's; the details the issue leaves open are fixed here.

## Units, pairs, classes

- Units are mid-line words of T768's loader (ZL3b-n and IT2a-n, sections B and A), every one with at least one pair. T771 kept only units whose offset and index partners differ; T773 does not, so the unit counts differ from T771's.
- A unit at index k pairs with the earlier word D words back in its paragraph, D = 3 to 12, counted in reading order across line breaks (paragraph bounds and unreadable lines as in T357's `same_para` and `ok`). Bins: 3-4, 5-6, 7-8, 9-10, 11-12.
- Class of the earlier word: same line, line above, line two above. Words further up are dropped. Aligned = the line-above word that is the unit's offset partner (T348's `cover`, one glyph per space).
- Reuse = the unit's word equals the earlier word or lies one glyph edit from it (T771).

## Statistic

- Exchange: the units' words are exchanged within strata (page, fifth of the line, line parity), T768's strata. A pair's expectation is the share of its stratum's words related to the earlier word. The issue says the exchange runs within (page, fifth, parity, D bin, class); units carry up to ten pairs, so the exchange runs on units and the D bin and class are held fixed by comparing O/E within each bin and class.
- O/E per D bin and class, summed over pages. d1 = O/E(line above) - O/E(two above), d2 = O/E(line above) - O/E(same line), each the mean over the D bins where both classes have at least 100 pairs. 2,000 page bootstraps, `default_rng(773)`, 95% interval = percentiles 2.5 and 97.5.
- Call: line effect if both intervals lie above 0; distance if both include 0 and the gates pass; else mixed; untestable if a gate fails or d1 or d2 has no bin.
- Primary: all candidates. Beside, same rule and its own gates: inner candidates only (not the first or last word of their line, T407's rule), because line-final and line-initial words differ and the two-above words are mostly line-final. Beside: aligned against unaligned line-above pairs at matched D.

## Gates (16 of 20 each, committed before any observed reuse)

- (a) Each unit with a line-above pair takes, with probability q, the word of one of its line-above candidates; q is calibrated so line-above O/E reaches 1.30 on three exchanged copies. The call must be line effect in at least 16 of 20 copies.
- (b) The same with one candidate chosen among all of a unit's pairs, so the excess is alike across classes at each D, calibrated to the same line-above O/E of 1.30. The call must be distance in at least 16 of 20 copies and line effect in at most 4.
- A cell where either gate fails is untestable. Unplanted exchanged copies are reported.

## Counts before any observed reuse

Pairs by D bin and class, with expected reuse hits under exchange in parentheses (`count.json`, `count_inner.json`; all four cells in `tables.md`):

| ZL3b B, all candidates: D | Same line | Line above | Two above |
|---|---:|---:|---:|
| 3-4 | 22393 (913) | 8807 (339) | 0 (0) |
| 5-6 | 14288 (551) | 15081 (612) | 34 (2) |
| 7-8 | 7329 (263) | 20097 (854) | 271 (14) |
| 9-10 | 2418 (83) | 23075 (1001) | 841 (47) |
| 11-12 | 412 (16) | 22522 (954) | 2320 (121) |

- ZL3b B: 15,828 units, 139,888 pairs, 10,151 aligned. Bins in d1: 7-8, 9-10, 11-12 (two-above pairs exist only from D 7). Bins in d2: all five.
- The two-above words exist only for early words of a line, so d1 rests on D 7 to 12 and the same-line words thin out past D 8.
- Line-above and two-above words at one D come from different line lengths and positions. The inner-only variant and the aligned comparison are the checks on that.

## Amendment 1 (before any observed reuse)

The first gate run (output kept in `amend1/`) showed gate (b)'s plant was not neutral across classes. A unit took the word of one candidate drawn uniformly among its own pairs, so classes found in units with fewer pairs were planted more often: at line-above O/E 1.31 the same line stood at 1.43 and the line two above at 1.22 (ZL3b B; mean d2 -0.10 where the all-class plant should give 0). Distance-only clustering could not pass such a gate. The first run's calls (ZL3b B: line plant 15 line effect, all-class plant 12 distance) came from that plant.

Both plants now draw a distance D uniformly from 3 to 12 for each unit and take the word D back with probability q when that pair exists, and, for the line plant, only when it stands in the line above, so every distance is planted at one rate whatever its class. Rule, calibration goal (line-above O/E 1.30), thresholds and calls are unchanged. No score has been computed.

## Amendment 2 (before any observed reuse)

The second gate run (output kept in `amend2/`) still was not class-neutral: ZL3b B all-class plant O/E 1.33 same line, 1.31 line above, 1.24 two above (mean d1 +0.10). The classes differ in expected reuse per pair (two-above words are commoner: 5.2% against 4.0% in ZL3b B), so one planted hit raises O/E less there. A planted pure-distance effect has to raise O/E alike in every class at each D.

The plants now give each eligible pair its own chance, delta times the pair's expected reuse rate under exchange, and a unit takes the word of its first planted pair. delta is calibrated by bisection so line-above O/E reaches 1.30 on three exchanged copies, as before. The line plant is limited to line-above pairs; the all-class plant uses every pair. The fixture builds classes with different expected reuse (a rare-word class) and requires the all-class plant to hold the three O/E within 0.10 while a plant that ignores the expected rate (`plantflat`) fails it. The second run's gate (a) results (ZL3b B 15 of 20) came from the old plant and say nothing about the new one. The rule, goal, thresholds and calls are unchanged. No score has been computed.
