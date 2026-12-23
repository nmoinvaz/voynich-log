# T1649 plan: independent recount of T1632

Issue #1252. Committed and pushed before any count. The question is whether T1632's numbers follow
from its stated rule.

## What has been read

* `results/t1632/README.md` and `plan.md` on `origin/runs/i1235-t1632`.
* `results/t1606/README.md` and `plan.md` on `origin/runs/i1209-t1606`.
* The T1632 and T1606 rows of `tasks.csv`.
* `results/t1607/plan.md`, for Davis's hands, as the coordinator told me to.
* The markup of both IVTFF files (locus types, special characters) and the T442b table. Nothing was
  counted per page or per vowel.
* No t1632, t1606, t442 or t1600 script or log. I did not write T1632 or T1606.

## Exposure

* I rendered GC2a in T1619, T1633, T1635, T1636, T1642 and T1647 through T1607's code.
* My memory index has one line on T1632: supported, and one-page strata leaked page shares into its
  power file. The note behind that line stays unopened until the counts are pushed.
* I recall no T1632 code. No parse step below comes from memory.

## Runner

Mac mini, `python3.14 -I -B`, standard library, one process, `nice -n 10`, as the coordinator says.
The issue names surface-laptop-4 and Python 3.10.

## Data

`~/Source/voynich-log/dl/ivtff/GC2a-n.txt` and `ZL3b-n.txt`, and `results/t442/t442b_tables.json`,
table `GC`. Their SHA-256 must equal those in T1632's plan.

## Parse

1. A page header is `<fID>  <! $k=v ...>`. `fRos` is a page like any other.
2. A locus line is `<fID.n,XT>  text`. Keep it when the type `T` starts with `P`. Lines starting `#`
   are skipped.
3. In the text: drop `<!...>` comments. `<->` and `<~>` end a token. Drop every other `<...>`.
4. `[a:b]` reads as its first alternative. Drop the characters `{` and `}` and keep what is inside.
5. `.`, `,` and white space end a token.
6. GC2a: a unit is one `@NNN;` code or one character. Each unit becomes its value in table `GC`, or
   `?` if it has none. ZL3b is used as written, with `@NNN;` as `?`.
7. A unit of the count is a match of `(?:ch|sh)([eoay])` in one token.
8. The stratum is (`$I`, `$L`, `$H`), a missing field being `?`. `$H` is Davis's hand.
9. A page is eligible with 20 or more units. A stratum with one eligible page is left out. The pages
   left are the scored pages.

## Statistic, null, controls

* Per stratum, Pearson chi-square of pages by vowels, df = (pages - 1) x (vowels present - 1).
  Pooled ratio = sum of chi-square over sum of df.
* Null: 10,000 permutations of the units among the scored pages of each stratum,
  `random.Random(1632)`, one generator per file. p = (1 + permutations at or above) / 10,001, with a
  1e-9 slack on the comparison. The stratum p values use the same permutations.
* Null median, 99th percentile and largest: of the 10,000 pooled ratios. The percentile is the
  9,900th smallest.
* Planted draw: q is the stratum's pooled e share over its scored pages. The two e shares are
  q - .05 and q + .05, shifted inside 0..1 if needed. The other vowels keep their proportions. A fair
  coin per page picks the mix and every unit of the page is redrawn. 20 draws.
* Permuted draw: the stratum's units shuffled among its pages. 20 draws. Its margins are the
  manuscript's, so it is scored against the manuscript's null.
* Each planted draw is scored with its own margins on the same 10,000 position permutations.
* My generators are my own, so single draws need not equal T1632's.
* Leaf pairs: `fNr` with `fNv`. Facing: `fNv` with `f(N+1)r`. Both ids have no panel number, both
  pages are scored and share a stratum. Distance: half the sum of absolute differences of the four
  vowel shares, averaged over pairs. Null: share vectors reshuffled among the scored pages of each
  stratum, 10,000 times, `random.Random(1632)`. "Random pages" is the mean of the null means. p
  counts null means at or below the observed one.
* e and o only: steps 7 to 9 and the null again, keeping only e and o.
* README claim to check: strata S B ?, T A 1 and T B 5 each hold one eligible page.
* Plan claim to check: GC2a and ZL3b agree on the header fields used.

## Tolerances

* Exact values (pages, units, df, chi-square, ratios, observed distances, pair counts): equal within
  half the last printed digit.
* Every other tolerance is 4 x sqrt(SE_target^2 + SE_own^2) plus half the last printed digit. The two
  SE are equal unless both p differ, since both runs use the same draw count.
* p values and counts of passing draws: SE = sqrt(p(1-p)/n). Where either run sits at 0, 1 or the
  floor, both SE come from pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2). n is 10,000
  for a p and 20 for a count, and a count's tolerance is 20 times the share's.
* Null median and 99th percentile: SE = half the gap between the order statistics at ranks
  k +- sqrt(n q (1-q)).
* Null largest: SE = 1.2825 x the mean excess of the top 100 ratios over the 101st.
* Lowest and highest of 20 draws: 2,000 extra draws of each kind per file give ratios. SE is the
  standard deviation of the lowest (or highest) over 10,000 resamples of 20 from them.
* "Random pages" distance: SE = standard deviation of the null means / sqrt(10,000).

## Decision

Deciding rows are the values in the issue's hypothesis, all with their gates:

* GC2a: eligible pages (185, from the plan), pages scored, units, df, chi-square, ratio, p, null
  median, 99th percentile and largest, planted draws passing and their range, permuted draws passing
  and their range.
* ZL3b: ratio, chi-square, df, pages scored.
* The call: planted at least 18 of 20, permuted at most 1 of 20, at least 30 pages, p < .01.

**supported** if every deciding row passes and the gates and the call follow. **refuted** if one
fails, with the failing case. **undecided** if a check cannot run. Every other number in T1632's
README is compared too and a miss is reported, but it does not change the verdict.

## Outputs and reproducibility

`scripts/t1649_recount.py <dl> <outdir>` writes one JSON per file. `scripts/t1649_check.py` compares
them with T1632's printed numbers into `checks.csv`. The recount runs twice and the outputs are
compared with `cmp`. `-I` ignores `PYTHONHASHSEED`, so the two runs have random hash seeds, and no
value may depend on set order.
