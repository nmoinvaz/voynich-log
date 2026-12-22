# T893 plan · Independent recount of T886 (paragraph-foot single-reader starts)

Written before any check. Review only. Sources used for the rule: results/t886/plan.md and README.md,
results/t784/plan.md and REPORT.md, results/t885/plan.md and README.md. No T784, T885 or T886 script
is read or imported before the recount is finished. Data: dl/ivtff/ZL3b-n.txt and IT2a-n.txt.
Own script: scripts/t893_recount.py (stdlib only, own IVTFF parser).

## Hypothesis
T886's paired sample (73 pages, 28 variable, 33 single-reader starts of 221), X = 19 against 10.64,
exact upper p = .000785, and its insertion table follow from its stated rule when recomputed without its code.

## Rule as I read it (fixed now)
1. Page eligibility (T784, plan and report): numeric folio, $H 1..5, $L A or B, $Q not T, at least
   two paragraphs. Paragraph = P-locus lines from `<%>` to `<$>`; size = lines. Drawing-gap marks
   `<->` and `<~>` are word spaces (they do not change line counts).
   Loader check before use: ZL3b 131 pages and 251 adjacent pairs, IT2a 136 pages and 282 pairs
   (T784), 119 and 127 variable pages (T885), last-short counts 33 and 49 (T885), and the
   T885 margin hashes. If my loader misses these I trace the difference before going on.
2. Paired pages: eligible in both readings (131 expected), identical ordered P line keys in both
   (131 expected), first P line excluded from candidates, union of explicit `<%>` starts on the
   remaining lines, n = size of union >= 2 (73 expected). k = starts seen in only one reading.
   Variable page: 0 < k < n (28 expected). Single-reader starts total 33 of 221.
3. X = pages where the last union start is seen in only one reading (19 expected).
   Null: exchange states within page, so P(last single) = k/n. Exact upper tail
   P(X >= 19) by convolution with rational arithmetic (expected mean 10.64, p .000785).
   No Monte Carlo is needed anywhere in this recount.
4. Insertion: for each page whose last union start is single-reader, in the reading that lacks it,
   replay its paragraphs up to that line. Paragraph open there = merge; paragraph already ended =
   drop (lines after the explicit end skipped until the next start or page end). Insert just that
   start, keep every end and all other lines. Compare T885's short-last counts (last paragraph
   strictly shorter than the page mean, ties stay in the denominator) before and after on the 73
   pages, for ZL3b and IT2a, with the signed ZL minus IT gap in points.
   Expected: ZL merges 16, drops 1, short 14 -> 29; IT merges 2, drops 0, short 26 -> 27;
   gap -16.44 -> +2.74; twelve of ZL's seventeen insertions give a one-line closing paragraph;
   f84v.46 is the drop case.
5. Reading T886 code afterwards (scripts/t886_*.py): note set iteration order, merge rule,
   and any place where the stated rule and the code differ.

## Favors / refutes / abstains
Favored over the strongest alternative (T886's counts depend on loader details not in its plan)
when each stated number is reproduced from the rule alone. Refuted if any check below fails with
a concrete case (page, line). Undecided if a check cannot run. A failing check that traces to a
rule the plan leaves open (not to a numeric slip) is labeled "rule gap", and I report both readings.

## Checks (checks.csv)
C01 ZL eligible pages 131; C02 IT 136; C03 ZL pairs 251; C04 IT pairs 282; C05/C06 variable 119/127;
C07/C08 T885 last-short 33/49; C09/C10 T885 margin hashes; C11 common eligible 131; C12 identical
keys 131; C13 pages with n>=2: 73; C14 variable 28; C15 sum n 221; C16 sum k 33; C17 X 19;
C18 mean 10.64; C19 exact p to 3 s.f. .000785; C20 margins.csv page-by-page equal (n,k);
C21 T886 plan hash e7c67c31...; C22 ZL merges 16, drops 1; C23 IT merges 2, drops 0;
C24 ZL short 14 -> 29; C25 IT 26 -> 27; C26 gap -16.44 -> +2.74; C27 twelve ZL one-line closings;
C28 f84v.46 drop; C29 repairs.csv agreement per page; C30 T886 code vs stated rule.
