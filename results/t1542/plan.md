# T1542 plan (issue #1145): independent recount of T1131

Frozen before any count or check. Python 3.10.0 standard library only, one process, below-normal
priority. Solver not used (hash 73d38a1c, not built; stdlib task). Main checkout at bc3db064.

## Exposure (declared before counting)

Read before the plan: the issue bodies of T1131 (#734) and T1125 (#728); `results/t1131/README.md`
(including its per-page table of possible and expected tens, the forced-page count and the
conditioned p), `results/t1125/README.md`, `results/t495/results.md`, `results/t482/results.md`,
the ledger rows of T482, T495, T1125, T1131 and findings F561, F1206, F1216. Not read: any
t1131, t1125, t495 or t482 script or its imports, and the CSVs of results/t1131 and results/t1125.
So the expected values below are copied from those reports; the code is mine, but the targets are
not blind. Scripts named in the task (t184_192, t156_161, t162_169, t051_uniformity, the t044
spectrum, T110/T116, T421d, T055, T074 code, compare8.py) were read in earlier sessions; whether
T1131 imports any of them is checked only after the counts are pushed and then stated in README.

## Inputs

`dl/ivtff/ZL3b-n.txt` sha256 bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc,
`dl/ivtff/IT2a-n.txt` sha256 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5
(same hashes as in the T1125 report). Both read by a fresh reader in `scripts/t1542_recount.py`.

## Rule as I will implement it

1. Page set: pages whose ZL3b header holds `$I=Z` (zodiac, 12). The same page names are used in
   IT2a; IT2a's own `$I=Z` headers are checked to name the same set. For the group-size check on
   T482's wider frame, pages with `$I=Z` or `$I=C` in the ZL3b header (23).
2. Groups: on a selected page, an L-type locus (`<fNN.N,FL..>`, type letter `L`) joins the current
   run; a run restarts at an `@` flag, after any non-L locus, and at a page header. Every L locus
   counts as one label whatever its text (blind convention, toggled in item 8). Comments (`#...`)
   and blank lines do nothing.
3. Per page: N labels, k groups, m = number of groups whose size is a multiple of five (positive),
   t = number of groups of size exactly 10 (observed).
4. Conditioned null per page: uniform over ordered compositions of N into k positive parts with
   exactly m parts divisible by five (positions free, no ordering constraint). Tens count per
   composition = parts equal to 10. Exact integer counts by a part-by-part dynamic program over
   (sum, multiples, tens), cross-checked by direct enumeration of all compositions on every page.
5. D = total tens over the 12 pages; pages independent; the distribution of D is the exact
   convolution of the page distributions in integers; p = P(D >= 8) as a Fraction, ties included.
6. Forced page: every allowed composition holds at least one ten (min tens >= 1). Variable page:
   min tens < max tens. Expected additional tens = E[D] - number of forced tens.

## Checks (all exact; a check fails on any difference)

| id | check | expected |
|---|---|---|
| P1 | zodiac pages in ZL3b header | 12 |
| P2 | zodiac pages with L loci, ZL3b and IT2a | 12 and 12 |
| P3 | IT2a `$I=Z` page names equal ZL3b's | same 12 |
| P4 | 23-page frame (I=Z or C): pages with labels | ZL3b 17, IT2a 16 |
| P5 | groups on the 23-page frame | ZL3b 164, IT2a 45 |
| P6 | ZL3b group-size multiset on the 23-page frame | 1x126, 2x2, 3x6, 4x2, 5x5, 7x1, 8x1, 9x1, 10x8, 11x1, 12x3, 15x1, 16x3, 18x2, 19x1, 20x1 |
| G1 | group sizes per zodiac page, file order, both readings | f70v1 10+5; f70v2 19+10+1; f71r 10+5; f71v 10+5; f72r1 10+5; f72r2 5+15+9; f72r3 12+11+7; f72v1 20+10; f72v2 18+12; f72v3 18+12; f73r 4+16+10; f73v 4+16+10 |
| G2 | ZL and IT group sizes identical page by page | identical |
| M1 | groups divisible by five, zodiac pages, both readings | 15 (also 15 on the 23-page frame) |
| M2 | groups of exactly ten, zodiac pages, both readings | 8, on f70v1 f70v2 f71r f71v f72r1 f72v1 f73r f73v |
| C1 | page (N, k, m) | f70v1, f71r, f71v, f72r1 (15,2,2); f70v2 (30,3,1); f72r2 (29,3,2); f72r3 (30,3,0); f72v1 (30,2,2); f72v2, f72v3 (30,2,0); f73r, f73v (30,3,1) |
| C2 | allowed compositions per page equals enumeration | DP = enumeration on all 12 pages |
| C3 | forced pages | 4: f70v1, f71r, f71v, f72r1, each exactly 1 ten in every allowed composition |
| C4 | variable pages | 5: f70v2, f73r, f73v (0 or 1); f72v1 (0 or 1); f72r2 (0, 1 or 2) |
| C5 | pages with no possible ten | 3: f72r3, f72v2, f72v3 |
| C6 | expected tens per page | forced 1 each; f70v2, f73r, f73v 4/15; f72v1 2/5; f72r2 3/5; none 0 |
| C7 | E[D] | 29/5 = 5.8 |
| C8 | observed additional tens (8 - 4); expected additional (29/5 - 4) | 4; 9/5 = 1.8 |
| C9 | exact p = P(D >= 8) | 6004/84375 in ZL3b and in IT2a, = .07115852 to 8 places |
| C10 | call | p > 1/20 in both readings, so conditional excess undecided (exploratory) |

Exact small cases and toys (run before touching either transcription, exit 0 required):

- S1 N=15, k=2, m=2 gives exactly 2 compositions (5+10, 10+5), tens always 1.
- S2 N=20, k=2, m=2 gives 3 compositions (5+15, 10+10, 15+5) with tens 0, 2, 0 (never 1).
- S3 for every N <= 15, k <= N, m <= k: DP count equals direct enumeration, and the sum over m of
  the counts equals C(N-1, k-1).
- S4 planted unforced ten: pages (15,2,2) and (30,2,2) give P(D >= 2) = 2/5 and E[D] = 7/5.
- S5 parser toy: a synthetic ZL-style text with a Z page holding `@L` restarts, a C locus
  interrupting a run, a planted run of 10 and a planted run of 1,2,3,4 gives the planted sizes.
- S6 failing mutations: (a) free m (ignore the multiples condition) breaks S1; (b) parser that
  ignores `@` restarts merges the planted groups and breaks S5. `--mutate` must exit 1.

## Toggles (reported beside, not judged)

- T-text: count only L loci that hold at least one a-z letter after removing `<!...>` comments,
  with `{...}` letters kept; second variant with `{...}` content deleted (pre-T796 loader). If
  group sizes change, report the effect and judge under the reading that reproduces the logged
  values, stating which.
- T-flag: treat a `*` or `=` flag on an L locus as a restart too (the rule names only `@`).
- T-frame: select pages by header `$I=Z` in each file's own header instead of ZL's.

## Outputs

`scripts/t1542_recount.py DL OUT` writes `results/t1542/{pages.csv,distribution.csv,scores.csv,
checks.csv,toggles.csv}`; `README.md` holds the verdict and the unstated-steps table. Two runs
byte-identical. `checks.csv` lists each failing case as file:line. Verdict: supported if every
value matches and the call follows; refuted if one fails, with a concrete case; undecided if a
check cannot run.
