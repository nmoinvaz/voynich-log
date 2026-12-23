# T1432 plan (written before any count)

Recount of T175 (finding F177). Read before this plan: the T175 section of
results/t170_176.md, T175's row in tasks.csv, F177, README.md, the Repeats text in
artifact/index.html (the map's description of repeats), and issue #1035.

Exposure to declare: while looking up the layout of artifact/data.json (the map's data)
the first folio's stored values (f1r: repobs .0870, repexp .0643) were printed. The blind
pass does not read that file.

## What is counted

Per page, the share of words that repeat (observed) over the same share after shuffling the
page's words (expected); whether that ratio differs by section or by hand under a
page-label permutation. Nothing is read or decoded.

## Parse (blind reading)

1. ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt. Page = the folio tag of a page header.
   Section from $I, hand from $H.
2. Keep loci whose type starts with P. Join a page's lines into one word sequence.
3. Drop <!...>, <%>, <$>. <-> and <~> break words. [a:b] takes the first reading.
   Braces: keep the letters inside (committed loader). Also run with letters inside {...}
   deleted (loader as logged). Apostrophes are removed.
4. Split at . and , and space. Drop words holding any character outside a-z.
5. Glyphs: cth ckh cph cfh ch sh are one glyph each; every other letter is one.
6. A word repeats if it equals the word before, or one of the three words before is at
   glyph edit distance exactly 1.
7. Expected: mean share over 20 shuffles of the page's words.
8. Page value: log(observed/expected); pages with either at 0 are left out.
9. Groups (sections; hands) with at least 5 such pages are kept.
10. Group ratio: exp of the mean page value.
11. Statistic: sum n_g (mean_g - grand)^2 / N over kept pages. p = (hits+1)/(1001),
    hits = permutations of the labels among kept pages with statistic >= observed,
    1,000 draws.

## Tolerances

- Page counts: exact.
- Group ratios, hand range ends (shuffle values): within 4*sqrt(SE_t^2+SE_o^2)+0.005.
  SE_o = SD of that value over 200 repeats of the whole procedure with fresh seeds;
  SE_t = SE_o * sqrt(own draws / target draws), draws being the shuffle count.
- p values: within 4*sqrt(SE_t^2+SE_o^2)+0.0005, SE from the same 200 repeats, with
  target draws as read from the target's code. The narrower binomial form
  sqrt(p(1-p)/n) is reported beside it. At 0 or 1/(n+1) in either run, the pooled form
  from the issue.
- The call (neither p below .01): exact.

## Deciding rows

F177: herbal 1.26, recipes 1.37, biological 1.20, section p .033, hand ratios lowest 1.24
and highest 1.35, hand p .054, and the call. Page counts in the T175 section are deciding
too (they do not depend on the baseline). The T175 section's ratios and p values differ
from F177; F177 says it is a rerun after a map fix, so those are compared but not deciding.

## Rule

Supported if every deciding value matches and the call follows. Refuted if one fails under
the reviewed code's convention, with a concrete case. Undecided if a check cannot run.
Where values need the loader as logged, judge under it and report the committed loader's
values beside them. After the blind pass is pushed, unstated steps take the code's
convention and are listed in unstated.csv.
