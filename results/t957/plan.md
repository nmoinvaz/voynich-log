# T957 plan: does an independent recount reproduce T942's one-off words at line edges?

Independent review of T942. Written before any count. The reviewer saw only `results/t942/plan.md`, `results/t942/README.md` and the task row; no T942 or T865 code was read before the first recount.

## Hypothesis
T942's line-edge excesses follow from its stated rule, recomputed without its code.

## Rule rebuilt from the plan
* Files `ivtff/ZL3b-n.txt` and `ivtff/IT2a-n.txt`. Cells = file x page language (`$L=A` or `$L=B`).
* Tokens: words of P lines, labels excluded, drawing gaps `<->` and `<~>` read as word spaces (the plan's "T865 parse").
* Line = one P locus. Eligible = 3 or more words.
* h(word) = its type has count 1 over all the cell's tokens. e(l) = share of h among the cell's tokens of l letters.
* E_first = mean over eligible lines of h(first word) - e(len first word); E_last likewise.
* Null: tokens shuffled within each page, every line's length kept. Null sd of E.

## Method
1. Recount line, token and eligible-line counts, then E and null sd, from the files only.
2. The null sd is computed exactly (draw without replacement from the page: Var = sum over pages of m s^2 (N-m)/(N-1), over M^2) and cross-checked with 1,000 seeded within-page shuffles. A within-line shuffle (the task row's wording) is also reported, exactly; it is not the plan's null.
3. Parse steps the plan leaves open (commas, `[a:b]`, `{..}`, apostrophes, `@NNN;`, `?`, letter count of an extended glyph, glyph units, fRos) get a first guess from the plan alone. After the first recount, the reviewed code's conventions are read, listed in an unstated-steps table, and the numbers are judged under them. An unstated step is a plan defect, not a failing check.

## Decision rule (fixed now)
* supported: under the reviewed conventions every eligible-line count reproduces exactly, every E (8 values) to 4 decimals, every null sd (8 values) within 10%.
* refuted: any one of those fails, with a concrete case (file:line).
* undecided: a check cannot run.
* Favors over the strongest alternative (a parse difference alone moving E): the a-priori run and the convention run are both shown, so a miss is attributed to a named step.
* The call on the null sd depends on no Monte Carlo draw (exact); the shuffle run is a cross-check only.

## Checks
C1 line counts (eligible, 8 cells x edges share the count; also all P lines and tokens vs `reader.csv`), C2 E to 4 decimals, C3 null sd within 10%, C4 two runs byte-identical.
