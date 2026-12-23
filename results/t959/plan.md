# T959 · Does an independent recount reproduce T939's recto and verso line counts?

Written before any check ran. Inputs read: T939 plan.md and README.md, the T939 task row
(rule on #542), and the T787 task row for what a leaf and its tags are. No T939 or T787
script was read or imported. All code is scripts/t959_recount.py.

## Hypothesis
T939's counts (ZL3b and IT2a: 23 recto-win sheets, 16 verso-win, 7 ties, 46 sheets, 81
leaves, two-sided p .3368) and its power .96450 at 4:1 (false-call .02370) follow from its
stated rule when recomputed from the ivtff files alone.

## Rebuild (from the plan, in order)
1. Parse each page header `<fNNr>` / `<fNNv>` (exact `f[0-9]+[rv]`; multi-panel names such as
   f67r1 do not match) and its `$Q $B $H $L $I $F` tags. Count locus lines `<fNN?.k,xT...>`
   whose type T starts with P, anywhere on the page.
2. Candidates: `fNNr` with a matching `fNNv`; f101 out. Eligible: P lines on both faces; the
   same nonempty Q, B, H, L, I on r and v; H in 1..5; L in {A,B}; all quires (T included).
3. Sheet = (Q, B) with 1 or 2 eligible leaves. Recto sum R, verso sum V per sheet. Tie if R=V.
   X = sheets with R>V among untied. n = untied.
4. p = min(1, 2 * min(P(Bin(n,.5) <= X), P(Bin(n,.5) >= X))), inclusive tails, exact integers.
5. Power at 4:1: the sheet's larger total goes to the favored side with prob .8. For n = the
   observed untied count, power = P(call in the planted direction), a call being doubled tail
   <= .05 with the count on the planted side. False-call = P(call either way) at 1/2.
6. Report the unordered-pair hash under the stated recipe (repr of sorted tuples of sheet key,
   sorted leaf IDs, ascending pair of totals), trying the stated key/ID forms; this is a
   control, not an acceptance item, because the plan leaves the key and ID form unstated.

## Parse steps the plan leaves open
Taken from my reading of the files, then compared with the reviewed code after the recount.
Listed in README.md. Each is a plan defect to report, not a failing check.

## Decision (from the task)
- supported: sheet list, X, ties and p reproduce exactly, and power to 2 decimals.
- refuted: any of these fails; name a concrete case.
- undecided: a check cannot run.
Both ZL3b and IT2a are recounted; ZL3b decides. Everything computed is exact, so no Monte
Carlo draw bears on the call. T939's 200-draw gate counts depend on Random(939) and its code;
I do not reproduce them and label that out of scope (exact power replaces them).
