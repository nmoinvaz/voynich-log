# T1409 plan: recount of T082 and T083

Written before any count. Sources read: results/t082.md, results/t083.md, the task rows of T082
and T083, F089, F090, issue #1012, and the header and first lines of ZL3b-n.txt.

## Counts

1. Herbal A and herbal B tokens in ZL3b.
2. A/B token-mass overlap, 2,500 tokens each.
3. Herbal A half against half.
4. Pages of 50 words or more, each page's B-score.
5. Two-component Gaussian fit by EM, Ashman's D.
6. The B-score histogram by Currier language, and the A and B pages in the 0.05 to 0.15 band.

The Latin book pairs are out of scope and taken as printed.

## Parse steps (primary reading)

- File dl/ivtff/ZL3b-n.txt. Lines starting with `#` are skipped.
- A page header `<fNN> <! ...>` gives `$I` and `$L`. Herbal is `$I=H`. A page without `$L`
  is unassigned.
- All locus lines of all types are read, in file order.
- `<!...>` comments are deleted. `<->` and `<~>` break a word. Other `<...>` marks are deleted.
- `[a:b]` takes the first reading. Braces are removed and their letters kept.
- `@nnn;` becomes one placeholder sign `*`.
- `.`, `,` and white space break words. A word containing `?` is dropped.

## Definitions (primary reading)

- A/B samples: the first 2,500 tokens of herbal A and of herbal B.
- A halves: herbal A has about 4,100 tokens, so two disjoint samples of 2,500 do not fit. The
  primary reading is the first n//2 tokens against the next n//2.
- Overlap: sum over types of min(c1/n1, c2/n2).
- Page: all kept words of one folio header. Pages with at least 50 words are scored.
- B-score: (words ending in `dy`) / n - (words starting `ch` or `sh` and containing `or` or `ol`) / n.
- EM: weights 0.5, both sds at the overall sd, means started at (min, max), at the two
  quartiles and at mean -+ sd. Stop when the log-likelihood gains under 1e-12, or after 10,000
  passes. Take the start with the highest log-likelihood.
- Ashman's D: sqrt(2) |m1 - m2| / sqrt(s1^2 + s2^2).
- Bins: width 0.05, closed on the left, assigned with exact fractions.

## Variants, reported beside the primary

- Loader: braces and their letters deleted; `?` words kept; `,` joining words; `<->` deleted.
- Halves: first half against the rest; first 2,500 against the remainder; first 2,500 against
  last 2,500.

Variants do not decide the verdict. Where the reviewed code takes a step left open here, the
numbers are judged under its convention and the step goes to unstated.csv.

## Tolerances

- Every value above is deterministic in this reading, so it must match to its last printed
  digit: token counts and page counts exactly; overlaps to 0.1 point; component means and sds
  to 0.001; weights and D to 0.01; histogram cells and band counts exactly. F090's means
  (-0.04, +0.20) to 0.01.
- If the reviewed code turns out to draw its samples or its EM starts at random, each draw-based
  value matches within 4 sqrt(SE_target^2 + SE_own^2) plus half its last printed digit, with
  SE_target = own SE x sqrt(own draws / target draws). Own SE is the sd over 1,000 draws of the
  code's sampling rule, seed 1409, for one sample; target draws is what its code ran. Where a
  share sits at 0 or 1, both SEs come from pbar = (hits_target + hits_own + 1) /
  (n_target + n_own + 2), SE = sqrt(pbar (1 - pbar) / n).

## Deciding rows

- T082: herbal A 4,094; herbal B 2,808; A halves 66.8%; A/B 29.0%; the call that A/B is not
  below the smallest Latin pair (26.9%).
- T083: 193 pages; both means, sds and weights; D 2.70; the call D > 2; all 45 histogram cells.
- F089: 29.0%, 66.8%. F090: means, D, 193 pages, 11 A and 20 B pages in the 0.05 to 0.15 band,
  and that no other bin holds both A and B pages.

## Verdict

supported if every deciding value matches and the calls follow; refuted if one fails under the
reviewed code's reading, with a concrete case; undecided if a check cannot run.

## Run

Python 3.14 standard library, `python3.14 -I -B`, one process at `nice -n 10`, on the Mac mini.
The issue body names surface-laptop-4 and Python 3.10; the coordinator reassigned the run.
