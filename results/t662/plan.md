# T662 plan: does the opening tie cross a page turn?

Written and committed before any observed count. The gate phase never computes the observed count of the seven pairs or the observed MI on page-turn pairs. `scripts/t662_turn.py gate` builds the pairs, runs the null and plants. `score` runs only after this file is pushed.

## Rule as run

- Readings: ZL3b-n (primary), IT2a-n, GC2a (T637's adapter, then the same loader). A and B pages pooled. Language labels ignored.
- Pages: IVTFF file order. A page is kept when it has at least one paragraph-text (P) line. Foldout and multi-leaf pages (a digit after r or v, such as f67r1) are left out.
- Pair: the last P line of a kept page and the first P line of the next page in file order. The next page must be adjacent in the file, with no omitted page between. Labels, rings and circular text are not P lines.
- Facing: a verso followed by a recto of a later folio. Turned: a recto followed by the verso of the same folio. A verso followed by a recto after a folio gap (f11v to f13r) counts as facing, since the file lists no missing leaf. 3 of the 81 facing pairs sit across a gap.
- Opening class: first glyph of the first word, as in T658 and T586.
- Statistic, decides: count of the seven T658 pairs (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh), upper line first, lower line second.
- Statistic, secondary: T586's tie, the MI in bits over pairs whose glyphs differ.
- Null: the lower lines' openings are exchanged among pairs of the same class and the same paragraph role. 10,000 draws, Random(662). p is the upper tail, (1 + #null >= observed) / 10,001. The simulated null mean is checked against the exact mean.
- Role of the lower line: first (a multi-line paragraph starts it) or only (a one-line paragraph). Only "first" occurs, so each class is one pool.
- The seven pairs and their observed and expected counts come from T658 fcdec0b (results/t658/tables.md, within paragraphs). T658 is not on main, so they are constants in the script.

## Pairs per class

| Reading | Facing | Turned | Role pools (facing, turned) | Within-paragraph line pairs |
|---|---:|---:|---|---:|
| ZL3b | 81 | 86 | first 81, first 86 | 3,378 |
| IT2a | 81 | 86 | first 81, first 86 | 3,343 |
| GC2a | 81 | 86 | first 81, first 86 | 3,336 |

## Power gate

Planted strength: the within-paragraph excess of the seven pairs (sum of observed minus expected, T658) per within-paragraph line pair, times the class's pair count, rounded. That gives 4 hits for facing and for turned in ZL3b, 4 and 5 in IT2a, 4 and 4 in GC2a. Each plant swaps lower openings inside the class until the count has risen by that many, on 20 fresh shuffles. A hit is p < .01 against the class's own null. Fewer than 16 of 20 is untestable. 20 unplanted shuffles give the false positives.

| Reading | Class | Null mean | Hits needed for p < .01 | Planted | Plants completed | Detected of 20 | False of 20 | Gate |
|---|---|---:|---:|---:|---:|---:|---:|---|
| ZL3b | facing | 2.74 | 7 | 4 | 20 | 15 | 0 | untestable |
| ZL3b | turned | 2.10 | 6 | 4 | 20 | 14 | 0 | untestable |
| IT2a | facing | 1.19 | 4 | 4 | 16 | 16 | 0 | testable |
| IT2a | turned | 1.23 | 4 | 5 | 0 | 0 | 0 | untestable |
| GC2a | facing | 1.68 | 5 | 4 | 17 | 17 | 0 | testable |
| GC2a | turned | 1.38 | 5 | 4 | 9 | 7 | 0 | untestable |

Result: the primary reading fails the gate in both classes, and IT2a and GC2a fail it in the turned class. By the rule, the verdict is untestable for all three readings. The score phase withholds the observed count for any reading whose gate fails, so none is computed.

A completed plant needs a swap that raises the count by exactly the remainder, and the 80 or so pairs often have none left. IT2a turned and GC2a turned completed few or no plants. The gate counts each of those as a miss, as the plan fixed.

The gate is a descriptive sweep of planted excess (2 to 12 hits) in `t662.md`. It does not change the verdict.

## Checks

- Fixture: a toy page list (facing, turned, foldout, no-P page, folio gap, one-line paragraph) must give the expected pairs. `--mutate=foldout` lets foldout pages through and fails it.
- Exact mean of the seven-pair count under the shuffle must equal the mean over all permutations on a five-pair toy.
- Plant fixture: a plant raises the count by the target and keeps the multiset of openings.
- The simulated null mean must match the exact mean within four standard errors.
