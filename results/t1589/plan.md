## T1589 plan: independent recount of T408 (F432)

Written before any count.

### Read before this plan

- results/t408/t408.md, results/t405/t405.md, the T405 and T408 rows of tasks.csv, F432, the issue.
- The opening docstrings only of scripts/t408_last_lines_sized.py, scripts/t405_last_lines.py and
  scripts/vx.py. No code body, log or other output of these.

### Data

- ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt and IT2a-n.txt.
- ~/Source/voynich-log/dl/bible/Latin.xml.

### Parse

1. Page language is `$L` in the page header (A or B).
2. Paragraph lines are the loci of type P (any position mark, any subtype).
3. A paragraph opens at `<%>` and closes at `<$>`. A new page or `<%>` also closes an open one.
4. `<->` and `<~>` become spaces. Other `<...>` items are removed. `[a:b]` reads as `a`.
   `@nnn;` is removed.
5. Words are split at `.`, `,` and white space. Only letters are kept. Empty words are dropped.
6. Two loaders for `{...}`: `keep` keeps the letters inside, `delete` removes braces and letters.
7. Paragraphs need 3+ lines. Paragraphs whose last line has no inner word are left out.
   Inner words are all words of a line but its first and last.

### Statistic

- Bins are exact word lengths. In each bin, JS (base 2) between the type distributions of the
  target lines' inner words and of the other lines' inner words, pooled over paragraphs.
- Bins are weighted by the target word count. A bin with no other word is skipped.
- Other lines are all lines of the kept paragraphs but the target line, whole.
- Last, real: the last line, whole. Exact value.
- First, real: the first line's inner words, subsampled to the last line's inner count k (kept
  whole if it has no more than k). One subsample.
- Null, for both rows: per paragraph a random line other than the first and the last, subsampled
  to k. 500 draws, each row with its own draws. Null is the mean.
- p = (1 + draws with null >= real) / 501.

### Latin controls

- Words are the runs of letters in the `<seg>` texts, lowercased. The first words are poured
  into the ZL paragraph lines in order, each line taking its ZL word count.
- Planted: 300 types drawn without replacement from the types of the last 10,000 words of the
  whole Bible. Each inner word of a paragraph's last line is replaced with probability 0.3.
- Gates: poured last-line p > .05; planted last-line p <= .01.
- Calls, for A and for B: differ if p <= .01 in ZL and IT2a; ordinary if p > .05 in both; else
  undecided. A failed gate makes both control-failed.

### Tolerances

- Paragraph counts and exact values (last-line JS of the poured Latin and the four Voynich rows):
  equal to the last printed digit.
- Draw-based values (null mean, p, first-line JS, planted last-line JS, and every value of the
  planted row): |T408 - recount| <= 4 sqrt(SE_target^2 + SE_own^2) + half the last printed digit.
- n is the draw count of the target, taken as 500 until its code is read, then as run.
- Null mean: SE = sd of my null draws / sqrt(n), each side with its own n.
- p: SE = sqrt(p(1-p)/n) each side. Where either p is at 0, 1 or 1/(n+1), both SEs are pooled:
  pbar = (hits_target + hits_own + 1)/(n_target + n_own + 2).
- Values set by one random draw (first-line JS; planted JS): SE = sd of that value over 500
  subsamples (first line) or 200 plants (planted row), the same for both sides.
- Planted null and p also move with the plant: each SE adds the sd over the 200 plants of the
  value to the null-draw term above.
- Gates decided by one draw are judged by the same rule.
- The loader is the one as run when T408 was logged, if the logged values need it. The other
  loader's values are reported beside it.

### Deciding rows

All of them: the paragraph count, last JS, null, p, first JS, null and p of each of the six rows
of the report's table (F432's numbers are among these), both gates and both calls.

- supported: every deciding value matches and gates and calls follow.
- refuted: one fails, with the concrete case.
- undecided: a check cannot run.
