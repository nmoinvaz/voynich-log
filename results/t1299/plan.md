# T1299 · Independent recount of T620 (hand 2, k/t drift)

Written before any slot was counted. Python standard library only; own parser; none of T620's or T383's
scripts, logs or result files read before the blind counts were written (`blind_counts.json`, sha256 in README).
Read before counting: results/t620/plan.md, README.md, t620.md and F690 only. STRUCTURE.md was not read
(it cites T383's findings).

## Hypothesis
T620's ZL3b-n result follows from its stated rule when recomputed by a reader who did not write T620 or T383.

## What would favor / refute it
- Favor: every deciding value below matches under the blind reading, or under the reviewed code's convention
  where the plan leaves a step unstated (that convention is then listed in the unstated-steps table).
- Refute: one deciding value fails under the reviewed convention, with a concrete case (file:line in checks.csv).
- The blind reading is run once. Its counts are written out before the reviewed code is opened. Anything run
  after that is labeled as such. A blind mismatch that disappears under the reviewed convention is a plan defect,
  not a refutation.
- Undecided if a deciding check cannot run.

## Blind reading of the rule (fixed now)
1. Data `dl/ivtff/ZL3b-n.txt` (also IT2a-n.txt, not deciding). Page header `$H=2` and `$L=B`.
2. Paragraph lines: locator type (after the comma) containing `P` (`@P0 +P0 *P0 =P0 +Pb ...`). Labels,
   circular, radial text excluded.
3. Text: drop `<...>` tags except `<->` and `<~>`, which become word breaks; `.` and `,` break words;
   `{x}` keeps x; `[a:b]` keeps a; apostrophes dropped; words containing `?` or `@..;` are dropped.
4. Slot: every EVA letter `k` or `t` in a word (including inside cth, ckh). Frame: the word with every k/t
   replaced by `K`. Slot index: which K, counted from the word start. Frame rate: t share among all hand-2
   slots at the same (frame, slot index). Residual: t mark minus rate. Keep (frame, slot index) groups that
   hold both k and t.
5. Leaf: numbered folio, both sides and panels together; book order by number. Page: folio side/panel as headed.
6. Halves: first 23 pages vs last 23 pages in book order; O/E = observed t / sum of rates.
7. Gaps: between successive leaves, at least 4 leaves on each side. Score = sum over the two sides of
   (residual sum)^2 / slot count. Ties go to the earlier gap.
8. Order test: 9,999 random orders of the leaves (each leaf's residual sum and count kept whole), rescan each,
   p = (1 + draws with max >= observed) / 10,000.
9. Boundary: Q or I differs between the last page before and the first page after the gap. Eligible transitions
   counted among the gaps. Location p = exact fraction of the gaps whose distance (in gaps) to the nearest
   eligible transition is <= the observed peak's distance. Q, I and union.

## Deciding rows (ZL3b-n)
| Row | T620 value | Rule |
|---|---|---|
| pages | 46 | exact |
| leaves | 22 | exact |
| slots | 3662 | exact |
| gaps | 15 | exact |
| half ratios | .73 / 1.14 | exact at 2 decimals |
| best gap | f75v / f76r | exact |
| t O/E before / after best gap | .735 / 1.117 | exact at 3 decimals |
| order p | .0533 | draw-based: |mine - .0533| <= 3 SE, SE = sqrt(p(1-p)/9999) from my p |
| eligible transitions Q / I / either | 3 / 2 / 4 | exact |
| nearest distance Q / I / either | 1 / 0 / 0 | exact |
| location p Q / I / either | .4667 / .1333 / .2667 | exact (fractions of 15) |

Tolerance is fixed at 9,999 draws, T620's count, so the window does not shrink with extra draws.
A larger run (99,999 draws) is reported beside it and does not decide.

## Not deciding (reported)
- The other 14 gap rows (ratios and scores, 3 decimals), compared exactly; mismatches listed.
- IT2a-n row (slots 3659, p .0494, same tables).
- Controls: 20 planted trials (shift 0.70 k before / t after the lower-median gap) and 20 shuffled-mark trials,
  499 orders, my own seeds; counts compared with 20/20 and 0/20. The five-gap artificial boundary check
  (1/5 and 3/5). These test T620's design, not the recount.
- Decisions on whether order p <= .01 or the location p <= .05 hold are unchanged from T620 by construction.

## Runtime
One process, nice -n 10, well under 20 minutes. Seed: Random(1299).
