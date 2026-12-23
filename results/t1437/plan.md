# T1437 plan (written before any count)

Recount of T075, T076 and T077 (results/t075.md, t076.md, t077.md, their task rows, F073, F074,
F075). No script or other output of the three is read before the blind pass is pushed. No decoding.

## Blind parse (natural reading)

- Voynich: dl/ivtff/ZL3b-n.txt, paragraph loci (type P) only, one locus = one line. Language from
  page header $L (A or B). Comments removed, <-> treated as a space, <%> and <$> dropped,
  [a:b] takes a, {..} keeps its letters, "." and "," split words. Words holding ? or @ codes
  are dropped.
- Also run with {..} deleted (letters inside braces removed), reported beside the main reading.
- Latin: dl/bible/Latin.xml, verse text, lower case, accents stripped, letters a-z only, first
  40,000 words, cut into 8-word lines.
- Line-initial = first word of a line. Line-final = last word. Mid-line = all but first and last.
- s- and d- words: first glyph s or d (sh is another glyph in Voynich). Rest = the word after it.
- T075: top 30 rests of line-initial s-words; Spearman of line-initial s counts against mid-line d
  counts and against mid-line s counts; difference = first minus second.
- T076: stem = word minus final m or n; top 20 stems of line-final m-words; same two Spearmans
  against mid-line n and mid-line m stems.
- T077: rests k with at least 10 tokens of s+k and of d+k in the whole text; surplus = log of
  line-initial share over mid-line share, shares over all words in that position, add 0.5 to each
  count; Spearman between the s and d surpluses across rests.
- Positive copies: T075 all line-initial d- written s-; T076 all line-final -n written -m; T077 a
  random half (seeded) of line-initial d- written s-.

## Tolerances

- Exact rows (counts, rhos, differences, shared rests, T059-style values without draws): equal at
  the last printed digit (integers equal; two-decimal values round to the printed value; "nan"
  must be nan).
- Draw-based rows (only the T077 50% conversion: its shared-rest count and rho, if the reviewed
  code draws at random): |recount mean - target| <= 4 * sqrt(SE_target^2 + SE_own^2) + half the
  last printed digit, with SE_own = SD/sqrt(n_own) over n_own = 200 seeds and SE_target =
  SE_own * sqrt(n_own / n_target), n_target = the draws the reviewed code ran (read after the
  blind pass). If both runs never vary, equality is required. A nan rho matches nan.
- Shares at 0 or 1: none expected; if one occurs, SE from the pooled value as in the issue.

## Deciding rows

Every number in the three report tables (s/m-word counts, both rhos, difference, shared rests,
T077 rho), and every number in F073, F074 and F075 (scores, differences, rest counts, rho range
0.55-0.81), plus the control outcome and call of each:

- T075 positive difference below 0.2, so control-failed.
- T076 positive difference below +0.2, so control-failed.
- T077 Latin shared rests too few for a rank correlation (2), so control-failed.

## Decision

- supported: every deciding value matches and control outcomes and calls follow, judged under the
  reviewed code's convention where the reports and rows leave a step unstated (listed in
  unstated.csv). If the values need the loader that deletes {..} letters, judge under it and report
  the committed loader's values beside them.
- refuted: a deciding value fails under that reading, shown with a concrete case.
- undecided: a check cannot run.

The recount runs twice and the outputs are compared with cmp.
