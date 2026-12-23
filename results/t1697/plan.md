# T1697 plan: does an independent recount reproduce T1690's e/i page-lean correlation?

Issue #1300. Review only. Reviewer wrote none of T1690, T1679, T1663 or T1639. No decoding.
Written before any count of mine. The material read first: results/t1690, t1679 (README, plan),
t1639 (pairs.md, plan), t1663 (plan), and the T1690/T1679/T1663/T1639 task rows' text as supplied.
No t1690/t1679/t1663/t1639/t1600/t442 script is opened, imported or run before `blind.csv` is saved.
Environment: Python 3.13 (task says 3.10; standard library only, no feature beyond 3.10), one
script family `scripts/t1697_*.py`, at most 4 processes under `nice -n 10`.
`git log -1 --format=%h -- solver`: not applicable, no solver is run (VOYNICH_APPROX unset).

## Target (T1690 README, IT2a)
47 pages enter; r .301; p .0578 (577 of 10,000, one-sided, within language x section
permutations); forecast 1000 of 1000 and positive control 20 of 20 with p < .01; null arm 0 of 20;
sign agreement 34 of 47, p .0125, permutation mean 56%; permutation r mean .112, 95th .311,
99th .388, max .541; verdict refuted (p > .05).

## Rebuild (from the plans only)
1. Loader: `P*` loci (locus type starting P) with locators `@` and `+`; words split at `.`;
   words containing `?` or `!` dropped; lines with 4 or more remaining words kept. IVTFF markup
   `<%>`, `<$>` removed; `<->` handled by the variant check below. IT2a has no `{}`, `[]`, `@nnn;`
   or apostrophes (checked by grep of the file for those characters before counting).
2. Loader gate (T1639 pairs.md, IT2a): 3,833 lines, 25,726 mid-line tokens, and each listed twin
   word's pooled mid-line count. Variants tried in this order, all fixed now, and the first that
   passes every count is the loader: (a) `<->` is a word separator, locators @+; (b) `<->` deletes
   (joins) its neighbors; (c) both with locators @ + * =. If none passes, the loader is
   undecided and every downstream number is judged only as "does not follow from the stated rule".
3. Twins: pairs.md IT2a, e: 12 twins; i: 9 listed less `aiiin`/`aiin` = 8 (T1679 plan). Longer form
   is A. Mid-line word = not first or last of its (kept) line.
4. Strata: Currier language `$L` (missing `?`) x class x twin x fifth, fifth = `5*i // (n-1)`.
5. Cell: page x class. `O` = A tokens, `E` = sum n K/N, `V` = sum n(N-n)K(N-K)/(N^2(N-1)),
   N and K pooled over the whole file, exact fractions. `z = (O-E)/sqrt(V)`.
6. T1679 check: cells with V >= 1: expect 177 cells on 109 pages (91 e, 86 i), mean z^2 4.560;
   Currier B 140 cells mean z^2 5.37, A 37 cells 1.51; e 3.68, i 5.49.
7. Entered pages: V >= 2 in both classes (exact fractions). r = Pearson r of the two z across them.
8. Null: within each group (`$L` x `$I`, missing `?`) shuffle the e scores and, by their own draw,
   the i scores. A singleton group does not move. p = (1 + count(r_perm >= r_obs - 1e-9)) / (N+1).
   Equivalent shortcut: shuffling one vector within groups gives the same law of r (only the relative
   permutation matters); I use it and state so. Own draws: 10,000 (seed 1697, like-for-like) and
   1,000,000 (seed 16970, to pin p). The null mean of r and the null mean sign agreement have exact
   forms (below) and are computed exactly.
9. Plant: copies keep every stratum's N and K; each page gets theta ~ N(0, .6^2), shared by both
   classes; within a stratum tokens are independent Bernoulli with odds s*exp(theta_page), s found by
   bisection so the expected total is K, redrawn until the total is K. Forecast: 1000 copies (seed
   16971); control: 20 copies (seed 16972); null arm: 20 copies with theta = 0 (seed 16973); both
   arm (not deciding): 200 copies, shared theta plus a separate theta (SD .6) per class (seed 16974).
   Each copy has its own 10,000-draw permutation null, p as in 8.
10. Sign agreement: z_e and z_i both > 0 or both < 0 (a zero is counted as disagreeing).

## Tolerances (fixed now)
* Exact values (line, token and twin counts; page and cell counts; mean z^2 to its printed digits;
  r to 3 decimals; sign agreement count): must match the printed digit.
* Draw-based value (p, a copy count, the null's mean, percentiles): own value within
  `4*sqrt(SE_t^2 + SE_o^2) + half the last printed digit` of the target.
  * p and shares: SE_t = sqrt(p(1-p)/10,000) from the target's own p; SE_o from my own draw count.
    Where a count or share is 0 or all draws, or sits at 1/(draws+1): pbar = (h_t + h_o + 1) /
    (n_t + n_o + 2), SE = sqrt(pbar(1-pbar)/n) for each side. A gate decided by one draw (20 of
    20, 0 of 20) is judged the same way, in shares, half digit = 0.5/n_t.
  * Null mean of r (exact for mine): SE_t = sd(r_null)/sqrt(10,000), SE_o = 0.
  * Percentiles: SE_t from the order-statistic formula sqrt(q(1-q)/n)/f(x_q), f from my 1,000,000
    draws; SE_o likewise. The largest of 10,000 has no usable SE: reported, not judged.
  * Forecast copy r median: SE = 1.2533 sd/sqrt(1000) each side; lowest and highest are reported
    against my range, not judged.
* Hash-seed dependence: the script sorts everything; I run PYTHONHASHSEED 0 to 4 and report the
  spread. Two runs must be byte identical.

## Deciding rows (blind.csv `deciding = yes`)
Loader counts; pages entered; r; p of r with its Monte Carlo error and the call (p > .05 =
refuted); forecast gate; positive control gate. Verdict: supported when all match and the gates and
the call follow; refuted if one fails (with file:line of a concrete case); undecided if a check cannot
run. Not deciding: sign agreement and its p, null arm, both arm, permutation r mean/percentiles,
T1679's cell and z^2 checks (used to locate unstated steps), forecast r summary, GC2a (needs T442's
EVA table; out of scope, not run).

## Order
1. This plan. 2. `t1697_count.py` counts and gates, `blind.csv`, `checks.csv`. 3. Only then read
`scripts/t1690*.py`, `t1679.py`, `t1663.py`, `t1639*.py`, `t1600.py` and note differences in README.
