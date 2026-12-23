# T1272: independent recount of T742 (F837)

Written and pushed before any count. Issue #875.

## Independence

Read before the counts are pushed: `results/t742/plan.md`, `t742.md`, `freeze.txt`, finding F837,
the issue, and the data files. One further input the plan names is read as data:
`results/t442/t442b_tables.json` (sha256 688e8b0a..., equal to the one in `freeze.txt`).
No `scripts/t742*` or T742 log is opened, imported or run. The other scripts the plan cites
(T328, T343, T658, T705, T708, T721, `vx`) are not read either. I have no memory of T742's code;
this is a fresh session, and the memory note on the T742 replay was not opened.

Run: macOS (arm64), `python3.14 -I -B`, standard library only, one process at `nice -n 10`.
The issue names surface-laptop-4 and Python 3.10; the coordinator's instruction overrides it.

## Data

`~/Source/voynich-log/dl/ivtff/{ZL3b,IT2a,GC2a,FG2a,CD2a}-n.txt`. sha256 of each is logged.

## Parse steps

1. Page header `<fN>  <! ... $L=X ...>`. Locus line `<page.n,cT..>  text`; paragraph locus if
   the type letter after the indicator `c` is `P`.
2. Flags: `<%>` starts a paragraph, `<$>` ends one, `<->` is a drawing gap. `<~>` is a token
   break, not a gap. All other `<...>` is removed.
3. Text: `[a:b]` becomes `a`; `{` and `}` are removed. Tokens split on `.`, `,`, `<->`, `<~>`.
   Empty tokens are dropped.
4. Units. FG2a, CD2a, GC2a: first unit of a token is `@nnn;` or one character; in FG2a DZ, HZ,
   PZ, FZ are one unit. The pooled table (FG, CD, GC) gives an EVA string. A unit that is `?`,
   `@...`, absent or mapped to `?` is unmapped.
5. ZL3b and IT2a (EVA): a token is usable if it is all `a-z` after step 3. Its glyph is the
   first of ch, sh, cth, ckh, cph, cfh, or one letter.
6. Class: y, o, d, s, q, ch, sh, t, k, p, f, other. cth, ckh, cph, cfh give t, k, p, f.
7. Opener: the first usable token (EVA) or the first token with a mapped first unit (native).
   A line with none is dropped before lines are paired.
8. Rows: consecutive paragraph loci in file order on one page with `$L` = A or B, where the
   lower line has no `<%>` and the upper line no `<$>`. Row = (page, upper class, lower class).
9. Seven pairs: y>o, y>d, o>q, d>q, s>q, q>ch, q>sh.
10. Post-gap rows (ZL3b): as step 8, both lines having a `<->`; the word is the first usable
    token after the first gap. A line with no usable token there is left out of its pairs.
11. Map check: paragraph loci with the same `page.n` in ZL3b and the native file and the same
    token count, all pages. Keep those whose first ZL token is all `a-z`. Native class is that
    of the first token of the native line; unmapped is a miss. Eight classes (t, k, p, f
    fold into other), and twelve.
12. Gap check: a gap is a `<->` with a token on each side, in any paragraph locus. Primary:
    the same `page.n` in ZL3b holds a gap. Stricter: a ZL gap on that line with the same number
    of tokens before it; and that share on lines with equal token counts.

## Statistics

* Observed: rows whose pair is one of the seven. Expected: sum over pages and pairs of
  (rows with upper a)(rows with lower b)/(rows on the page). O/E is the ratio.
* Null: shuffle lower classes within each page, 10,000 draws. p = (1 + draws >= observed) /
  10,001.
* Interval: 2,000 whole-page bootstrap draws, sum observed / sum expected, percentiles 2.5 and
  97.5 by linear interpolation. Repeated 50 times; my bound is the mean, its Monte Carlo
  standard error the standard deviation over the 50.
* Gate: cut = smallest total with inclusive upper tail < .05 under the null. A trial shuffles
  within pages, draws a target from Binomial(n, min(1, 1.37 E/n)), then swaps lower classes of
  two rows on one page, keeping swaps that raise the total without passing the target, until it
  is reached or none is left. Detected if completed and the total reaches the cut. 1,000 trials
  give the detection rate r.

## Tolerances

* Counts (totals, rows, pages, map agreements, gaps): exact.
* Exact values (expected, O/E, shares): equal T742's printed value after rounding to its
  number of decimals.
* p: |T742 - mine| <= 3 sqrt(p(1-p)/10,000) with p my estimate, plus half of T742's last digit.
* Interval bounds: |T742 - mine| <= 3 SE + 0.005 (half of T742's last printed digit).
* Gate: |T742 detected/20 - r| <= 3 sqrt(r(1-r)/20). With r = 1 that requires 20 of 20.

## Deciding rows

Every number in F837: for FG2a and CD2a the observed total, expected, O/E, interval, p, map
share and agreement count, and gate; CD2a's gap counts and share; the reference O/E of ZL3b,
IT2a and GC2a; the ZL3b total 647, IT2a total 648 and post-stem total 49; and "every pair above
1.3 in every reading". The other numbers in `t742.md` (rows, pages, E of the post-stem control,
per-pair counts, confusion tables, map lines) are compared and listed but do not decide.
F837's "rerun here: score identical" and "hashed before scoring" are process statements; the
hashes in `freeze.txt` are checked after the counts, the rerun is not.

## Decision

supported if every deciding row matches; refuted if one fails under T742's convention for the
steps left open above, with the concrete case; undecided if a check cannot run. Where my steps
differ from T742's code, the step goes to `unstated.csv` with its effect, and the verdict uses
T742's convention.
