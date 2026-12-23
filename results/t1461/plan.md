# T1461 plan: recount of T413b (F438), written before any count

Sources read so far: issue #1064, results/t413b/t413b.md, rows T413 and T1461 of tasks.csv, F438, and the
docstring (not the code) of scripts/t413b_last_word_junction.py, because the report does not state the pairs,
the junction, the controls or the decision rule in full.

## What is counted

For ZL3b-n.txt and IT2a-n.txt (dl/ivtff), Currier A and B (page header $L): margin-line last pairs, mid-line
pairs, the junction z of the last pairs, 100 matched mid-line samples with their z (5th percentile, median,
95th), the excess ratio, the call, the share of pairs with the same glyph on both sides of the space (last and
mid), the paragraph-last pairs (n, z). The same for Latin poured into ZL's lines and for ZL with 50% of the
margin lines' last words swapped.

## Parse

1. Loci of type P only (running text). A line containing <$> is a paragraph's last line.
2. Remove <!...> comments, <%>, <$>. <-> is a drawing gap and a word break. <~> is a word break.
3. [a:b] gives a. @nnn; and ' and ? are dropped. Two loaders: "committed" keeps the letters inside {...};
   "logged" deletes {...} with its contents.
4. Words split at . and , ; only a-z kept; empty words dropped.
5. Glyph units: cth, ckh, cph, cfh, ch, sh, else one letter.
6. Lines of 3+ words (0-based words 0..n-1). last = (n-2, n-1) in lines that are not paragraph-last.
   mid = (k-1, k) for 2 <= k <= n-2 in all lines of 3+ words. A pair is dropped if a drawing gap lies between
   its two words.
7. Junction: plug-in MI of (last unit of left word, first unit of right word). Null: right units permuted
   among the pairs of the same page, 100 times. z = (MI - null mean) / null sd (population sd).
   excess = MI - null mean.
8. Matched sample: for each (page, right-word length band 1-2, 3-4, 5-6, 7+) holding k last pairs, k mid pairs
   of that cell drawn without replacement, with replacement if the cell has fewer than k, none if it is empty.
   100 samples. 5th percentile = 6th smallest of 100; 95th = 95th smallest.
9. Excess ratio = excess of last pairs / median excess of the 100 samples.
10. Latin: dl/bible/Latin.xml verse text, lowercased, words = runs of a-z, poured once in file order into
    every ZL P line, keeping word count, gaps, paragraph ends, page and language. Glyph = letter.
11. Swap: each ZL margin line, with probability .5, gets as last word a random other running-text token of the
    same page with the same number of units; no donor, no change.
12. Rule per transcription and layout: weaker if z_last < matched 5th pct and ratio < .5; as mid-line if
    z_last >= matched 5th pct; else between. Latin passes if z_last >= 5th pct; the swap passes if
    z_last < 5th pct. Control-failed if either fails in either layout.

## Seeds

Seed 1 is the recount. Seeds 1 to 20 give the standard error of every draw-based value (sd over seeds).

## Tolerances

- Exact (no draws: pair counts, paragraph-last n, same-glyph shares outside the swap rows): equal to the last
  printed digit.
- Draw-based (every z, percentile, ratio, and the swap rows' same-glyph shares):
  |T - own(seed 1)| <= 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit,
  SE_target = SE_own * sqrt(own draws / target draws) (equal to SE_own at 100 permutations and 100 samples,
  revised only if the code, read after the blind pass, ran other counts).
- F438's ratio range 1.03-1.25 and swap range .43-.46: each end is checked like the draw-based value it is.

## Deciding rows

Deciding: all pair counts and paragraph-last n; every value in the Latin and swap rows; F438's 1.97, 2.15 and
.43-.46; both controls' outcomes per layout; the six layout calls of the Latin and swap rows; the four Voynich
calls and the two control-failed layout verdicts.

Not deciding (exploratory in the task): the Voynich rows' z, percentiles, ratio, same-glyph shares and
paragraph-last z, and F438's 1.03-1.25.

Control outcomes follow from seed 1. The share of seeds 1-20 giving each outcome is reported, not judged.

## Decision

supported if every deciding value matches and the control outcomes and calls follow; refuted if one fails
under the judging reading, with a concrete case; undecided if a check cannot run. The judging reading is the
reviewed code's convention wherever a step above was unstated, under the loader as it ran when the task was
logged if the logged values need it, with the committed loader reported beside it.
