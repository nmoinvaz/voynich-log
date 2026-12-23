# T1279 · Independent recount of T808's page-order exposure audit

Review only. Python standard library. No draws anywhere in this check, so every value is an exact
count or a fraction of counts. Tolerance for every row: exact match (no Monte Carlo rows, so no
standard errors apply). No solver is called, so there is no solver revision to record.

Inputs allowed before the first count: results/t808/ plan.md, README.md, sources.csv, orders.csv,
F896, ZL3b-n.txt (and IT2a-n.txt for F877), and the archive docs/ORDRE_DES_PAGES.md. T808's scripts and
logs stay closed until pass-1 counts are written to pass1.csv and hashed. After that, parse steps the
plan leaves open are taken from the reviewed code and the numbers are judged under that reading.

## Claim under test (F896)

Each documented quire-13 sequence (Layfield, Davis, as S150 transcribes them) replaces 10 of 225
next-page pairs, 2 across quire joins (2 of 17), and removes the same four sheets from T787's sample.
F296: next page 10/225, quire joins 2/17. F743: facing 8/81, same leaf 0/86. F877 and F893 invariant.
19 findings over 5% under both orders, plus F301 and F302 under nesting.

## Method (fixed before counting)

1. Orders. Table 14 = orders.csv row S062 (leaves 77 82 78 81 75 84 76 83 79 80); Table 15 = row S036
   (76 83 77 82 79 80 75 84 78 81). Cross-check each against the four leaf-to-leaf passages that
   docs/ORDRE_DES_PAGES.md prints (T14: 82v>78r, 81v>75r, 84v>76r, 83v>79r; T15: 83v>77r, 82v>79r,
   80v>75r, 84v>78r) and against the five internal openings. Each leaf is read recto then verso.
   The ten leaves replace f75r..f84v in place; every other page keeps its slot. Identity = current order.
2. Pages. ZL3b-n page headers in file order, one page per header. Quire = $Q. Bifolio = $Q+$B.
   Foldout = folio id with a digit after r/v.
3. Replaced unit. A directed original pair (a, b) counts if it is not a consecutive pair of the new
   sequence. Entrants are counted apart. Fraction = replaced / original eligible. Flag = strictly > 5%.
4. Rows (exact counts):
   - R1 next-page pairs replaced, of all consecutive pairs (expect 225 originals);
   - R2 quire-join pairs replaced, of pairs whose $Q differs (expect 17);
   - R3 sheets leaving the eligible-sheet sample, with identities; sheets with four faces, all
     faces with enough text, inner faces not consecutive (a sequential sheet always opens at its
     middle, so its inner faces are consecutive);
   - R4 F743 facing pairs (verso then next recto) and same-leaf (recto then verso) pairs, adjacent
     pages that both carry a paragraph line, no foldout, replaced / eligible;
   - R5 F877 within-page consecutive paragraph pairs and F893 same-quire membership: exposed units;
   - R6 F296 = R1 and R2 restated;
   - R7 F198 (B turns, both pages hold a paragraph of 20+ words), F199 (facing subset),
     F270 (adjacent B pages with a 24-word block after the first line of each paragraph is omitted),
     F690 (hand 2 leaves, cuts with at least four leaves each side, changed if either bounding leaf
     or the split membership changes), F879/F294-group sheets;
   - R8 nesting: F301/F302 cross-fold leaf pairs and F879's bin on the original sample, reported
     only as far as the allowed documents define them.
5. Calibration. Where a denominator is quoted (81, 86, 68, 23, 81, 15, 26, 30, 251, 282) my parse
   conventions are tuned until the original frame size matches, then the replaced count is read.
   Such rows are labeled calibrated. A row whose denominator I cannot match is reported with my
   denominator and counts as a failed match only if the replaced count also differs.

## Deciding rows

Deciding: R1, R2, R3 (count and identities), R6, R4, R5 (zero exposure), the order cross-check in
step 1, and the flag status of F296 (quire joins only), F743, F198, F199, F270, F690, F879, F294.
Not deciding: F204, F271, F276, F284, F292, F295, F303, F305, F358, F400, F706, F301, F302. Their
frames are not defined in the allowed documents beyond sharing a family with a row above; I report
the shared-frame inference, and say so.

## Verdict rule

supported if every deciding row matches exactly; refuted if one deciding row fails, with the concrete
case as file:line in checks.csv; undecided if a deciding row cannot run.
Parse choices made before counting are in step 2 and in conventions.md; any change after pass 1 is
labeled exploratory and listed in the unstated-steps table.
