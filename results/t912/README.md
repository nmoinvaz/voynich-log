# T912 (#515): do common word types prefer a place inside the line?

## Answer

CONTROL-FAILED. IT2a-A failed both length-plant gates (828 of 1,000 against a bar of 900, and 41 against a ceiling of 30), and the filed rule counts every gate. The B cells passed every gate and control, so their numbers are shown as description outside the verdict: in both readings the plain null rejects (p = .0001, d .038 and .041), and the length-held null keeps part of it (d .0265 and .0287, under the .03 floor).

## Acceptance

| Item | Bar | Result |
|---|---|---|
| Source plant called template, both nulls | >= 900 of 1,000 | B: 1,000 / 1,000. A: 998 (IT2a), 992 (ZL3b) |
| Null plant called template | <= 30 | 4, 0, 1, 0 |
| Weak plant (d .02) called template | <= 200 | 38, 6, 0, 11 |
| Length plant fires plain null | >= 900 | B: 1,000, 1,000. A: **828 (IT2a, FAIL)**, 964 |
| Length plant called template, length-held | <= 30 | B: 0, 0. A: **41 (IT2a, FAIL)**, 13 |
| Null plant called free (B only) | >= 700 | 763 (IT2a-B), 778 (ZL3b-B) |
| 190 Bible stretches called template | <= 9 | 0 |
| 1,900 shuffled stretches called template | <= 30 | 1 |
| `python -I` rerun of gates and controls | byte-identical | 8 of 8 identical |

## Manuscript, descriptive (not the verdict)

| Cell | Lines 7+ | K types | d plain | d length-held | p plain | p length-held | Plain-null upper bound of d | Reading |
|---|---|---|---|---|---|---|---|---|
| IT2a-B | 2,074 | 52 | .0378 | .0265 | .0001 | .0023 | .0503 | undecided |
| ZL3b-B | 2,058 | 58 | .0410 | .0287 | .0001 | .0003 | .0512 | undecided |
| ZL3b-A | 891 | 11 | .0517 | .0427 | .0011 | .0012 | | template, not decisive |
| IT2a-A | 879 | 9 | | | | | | control-failed, not scored |

- B types with z > 2 (plain null): 10 of 52 (IT2a), 14 of 58 (ZL3b). Late types: `otar` (.636 mean place, z 3.7), `ar`, `otal`, `chedy` (.545, z 2.3). Early types: `qokey`, `qokeey`, `qokeedy`, `shey` (mean place .36 to .45, z -2 to -3). 25 of 52 and 27 of 58 types sit late.
- A first-line cells have no K types (92 lines or fewer); later lines give the same d as the whole cell.
- Beside, same rule: 21 of 22 Timm and Naibbe texts call free, one calls template; Dante verse calls template (d .053, .036).
- Plot: `t912.svg`. Tables: `scores.csv`, `types.csv`, `beside.csv`, `beside_edges.csv`.

## Deviations

- Source-plant d is B .06 and A .10, not the filed .04 and .06. The filed power table used the p-value alone. The call also needs a point d of at least .03, which fires at about 50% for a true d of .03. Pilot plants (200 copies, no manuscript statistic) gave 73% at B .04, 94 to 99% at B .05, 84 to 90% at A .08, 100% at A .10.
- The free-reachability bar is 700 of 1,000, set from pilot copies (75 to 78%) as the filed rule allowed. The plain page bootstrap doubled the null mean of Q (re-dealt copies had an upper bound of .0445), so the interval drops each page's own squared term.
- The length-plant targets are B .05 and A .07.
- A's "free" call is out of reach (re-dealt A copies get it in 2 to 3%).
- The verdict rule's "any gate" includes A. The coordinator ruled this; the score step first read A gates as non-blocking and, after the ruling, labels the verdict control-failed and keeps B as descriptive. No manuscript number changed.
- Not run: hands 1/2/3 and quire halves (the parse has no such labels), Macer lines (no local text). Dante stands in for verse.
- First-line cells use K >= 15 types.

## Run

Commands run through `scripts/t912_template.py` steps `reader`, `dry` (plants only), `gates 0..3`, `controls k/4`, `merge`, `det`, `score`, `beside`, then `t912_graph.py`. `t912_pilot_free.py` was the plant-only pilot. Gates and controls were committed (c4dc7684) before `score`.
