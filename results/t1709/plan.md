# T1709 · Independent recount of T850 (similar fill two lines away)

Reviewer built only from the READMEs and plans of T850, T849, T841 and their task rows.
No t841, t849, t850 or t846 script, csv or sample table is opened, imported or run before
`blind.csv` is saved. (One slip: the first five lines of results/t850/samples.csv were printed
while listing the folder. They were not used; every count below is rebuilt from ivtff.)
Solver not used. `git log -1 --format=%h -- solver` = 002d32b6.

## Hypothesis
T850's values follow from T850's stated rule. Decision rows (primary, parity 0):

| Reading | Pages | Paragraphs | Pairs | S | E | Reduction | p |
|---|---:|---:|---:|---:|---:|---:|---:|
| IT2a | 12 | 18 | 112 | 2.911 | 3.832 | 24.05% | .0001 |
| ZL3b | 12 | 18 | 114 | 2.816 | 3.802 | 25.93% | .0001 |

Descriptive (not deciding): parity 1 rows (IT2a 12/17/100/2.930/3.591/18.40; ZL3b 12/18/108/2.880/3.523/18.27).
Gate rows (deciding for "gate outcomes follow"): independent calls IT 2/100, ZL 4/100 (<=10);
one-step calls 0/100, 0/100 (<=10); slow detections IT 99/100, ZL 100/100 (>=80).
Upstream anchors (used to validate the loader, deciding the loader choice only):
T841 pooled ZL 258 paragraphs, 1,628 pairs, S 2.916, E 4.411, R 33.89%; IT 258 / 1,588 / 2.936 / 4.455 / 34.10%;
short omitted 452 (ZL) and 486 (IT), empty interiors omitted 0.
T849 clear ZL 23 pages, 47 paragraphs, 341 pairs, S 2.692, E 3.507, R 23.23%; IT 23 / 48 / 339 / 2.770 / 3.535 / 21.65%.

## Rule rebuilt
1. Read ZL3b-n and IT2a-n separately. Keep P-type loci (`,@P`, `+P`, `*P`, `=P`) with page $L=A or B.
2. Paragraph breaks: page change, `<%>` start, or after a line carrying `<$>` end.
3. Interior = drop first and last line. Keep paragraph if >=4 interior lines and none empty
   (glyph count 0). T850 uses these as the T841 qualifiers, then T849 "clear" membership.
4. Clear: paragraph on a page with $I=T (text only) or $I=S (recipes) that has no `<->` or `<~>`
   mark in any of its lines. (23 pages = 6 text + 17 recipe in T849.)
5. T850: retain interior positions 1,3,5,... (1-based; position 1 is paragraph line 2).
   Primary parity 0. Descriptive parity 1: positions 2,4,6,.... Require >=4 retained per paragraph,
   each parity separately. No joining of paragraphs.
6. S = sum |len_i - len_{i+1}| over successive retained lines / pairs. E = sum over paragraphs
   of pairs_p * mean |diff| over all unordered retained pairs, / sum pairs_p. R = 1 - S/E.
   Permutation null: permute retained lengths within paragraph, 9,999 draws, lower tail, ties
   counted, p = (1 + hits)/(1 + 9,999).
7. Gate: sorted full interior totals per retained-eligible paragraph assigned to ranks of
   synthetic scores; arm 0 e_i; arm 1 e_i+e_(i-1) with fresh e_(-1); arm 2 e_i + 3 s i/(n-1),
   s fair sign per paragraph; thin at parity 0, 999 permutations, call if p<=.05 and R>=.10.
   100 trials per arm per reading. My own RNG (random.Random seeded 1709,...); NumPy PCG64
   streams are not reproduced, so gate counts are compared by the draw rule below.

## Unstated steps and variants (declared before any count)
Loader variants, each applied to both readings:

| Step | Options |
|---|---|
| Glyph units | U1: cth ckh cph cfh each one glyph, ch and sh one glyph. U2: cXh and ch/sh as above plus nothing else. U0: every letter one glyph. |
| `{...}` (ZL) | B0: letters inside braces deleted (the loader as logged, before T796). B1: letters kept. |
| `[a:b]` | A0: first alternative. A1: second alternative. |
| `@NNN;` | E1: one glyph. E0: zero glyphs. |
| `?` | Q1: one glyph. Q0: zero. |
| `'`, `,`, `.`, spaces | not counted. `<!...>` comments, `<%>`, `<$>`, `<->`, `<~>` removed. |
| fRos | no page type or P loci; ignored. |

U2 is the same as U1 (kept to name that cth etc. means benched gallows only). Variant priority
for the deciding loader: the earliest in the order U1,B0,A0,E1,Q1 -> then single-factor
changes (B1, A1, E0, Q0, U0) -> that reproduces all T841 anchor numbers exactly. If none
does, the primary is U1,B0,A0,E1,Q1 and failures are reported against it. All variants are
printed in `variants.csv` with T841 and T849 anchors so the table supports the choice.

## Tolerances (fixed now)
* Pages, paragraphs, pairs, S, E, R, and the T841/T849 anchors: exact to last printed digit.
* p values: both at floor 1/(draws+1) = .0001 -> pooled rule. Target draws 9,999 (README), mine 9,999.
  pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2), SE = sqrt(pbar(1-pbar)/n) per run, n = 9,999;
  tolerance 4*sqrt(SE_t^2+SE_o^2) + 0.00005.
* Gate counts (out of 100): SE_t, SE_o = sqrt(p(1-p)/100) from each run's own proportion, pooled
  pbar when either count is 0 or 100; tolerance 4*sqrt(SE_t^2+SE_o^2) + 0.005; and the gate bars
  (<=10 negatives, >=80 plants) must hold.
* Hash order: nothing here depends on set or dict order (all lists in file order); run under
  PYTHONHASHSEED 0..4 and confirm identical output.
* Verdict: supported if every deciding row matches (primary rows, gate rows) and the call
  (both readings >=10% and p<=.05, gates pass) follows; refuted if one fails (with a concrete
  case); undecided if a check cannot run. Parity 1 rows are reported, not deciding.

## Amendment 1 (made after the first run showed mismatches against upstream anchors; exploratory)
First run, default loader U1 B0 A0 E1 Q1: IT2a T850 and T849 rows matched exactly, T841 IT row
differed in the third digit (S 2.938 vs 2.936), ZL3b rows differed, and ZL3b T841 omitted 456 short
paragraphs against 452. Changes, all loader conventions, none of them a new test:
* fRos excluded (it is not a page of the A/B map; explains 456 vs 452).
* Added apostrophe step P: P0 not counted, P1 one glyph each (ZL3b only has apostrophes).
* Loader chosen per reading as the variant maximizing exact matches on T841 and T849 anchors
  (T841 row, short, empty, T849 row counted twice), ties to the earlier of the declared order.
  T850 rows are held out of the choice, so a T850 match is an independent check.
* If no variant matches an upstream anchor, the residual is reported as an unreproduced upstream step.

## Amendment 2 (exploratory, after reading the reviewed glyph code)
Reading scripts/t832_gate.py after blind.csv was saved showed that its glyph count joins a line's
word tokens with no separator before splitting into glyphs, so a word-final c or s and a following
word-initial h or th can merge into one glyph. Added step J (J0 count per word, J1 join words first),
rerun with the same selection rule (T841/T849 anchors only, T850 held out). The first run's
blind.csv (before this step) had 3 failures, all T841 IT2a anchor rows (S 2.938 vs 2.936, E 4.457
vs 4.455, R 34.07 vs 34.10), none in a deciding row; every T850 row passed. Its copy is first_blind.csv.
