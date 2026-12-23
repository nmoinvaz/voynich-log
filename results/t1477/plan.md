# T1477 plan: recount of T412a and T412a2

Written before any count.

Read before the blind pass: results/t412a/t412a.md, results/t412a2/t412a2.md, the T412 row of
tasks.csv, F443, issue #1080, and the docstrings (not the code) of scripts/t412a_line_start_y.py
and scripts/t412a2_line_start_y.py, because the reports do not state the plant, the pour source,
the score or the rule in full.

## Parse (blind reading)

- Files: dl/ivtff/ZL3b-n.txt and IT2a-n.txt. Layout A or B is the page header's $L.
- Paragraph lines: locus type starting with P. A paragraph's first line carries <%> and is left out.
- Text: drop <...> tags (a drawing break splits words), take the first reading of [a:b], drop
  braces and keep their letters, drop @nnn; codes. Words split at . and ,.
- A line needs 3+ words. Word 1 is line-initial; words 2..n-1 are mid-line. A word with a
  character other than a-z is skipped but keeps its place.
- Glyphs: cth, ckh, cph, cfh, ch, sh are one glyph each, else one letter. Words need 2+ glyphs.
  Prefix is qo or the first glyph; rest is what follows.
- The deleted-braces loader (letters inside {...} removed) is run beside.

## Count

- Candidates: prefixes with 250+ mid-line tokens in the layout; the target's own prefix is the
  identity. Each is subsampled without replacement to the smallest candidate count, 400 reps.
- Score: mean log((count + 0.5) / (size + 0.5 V)) of the target rests, V = rest types of the
  layout's mid-line and line-initial words.
- Pages with target words are resampled with replacement each rep.
- Win share: share of reps with the best score (ties split). Gap: identity minus best other, mean
  and 2.5/97.5 percentiles.
- Controls: dl/bible/Latin.xml and German.xml, verses in file order, lowercased, accents
  stripped, a-z only, w to uu. Words are poured from the start into the ZL3b paragraph lines of
  each layout, keeping each line's word count. Plant: each line-initial source-letter word is
  rewritten with the target letter with probability min(1, 2 x target count / source count).
  T412a plants d to s (Latin), d to m (German); T412a2 plants e to m (Latin), d to m (German).
- Positive control passes if the source letter wins 95%+ in all four cells (T412a2 also fails a
  plant whose rate would pass 1). Negative: no letter with 100+ line-initial tokens has a
  non-identity winner at 95%+.
- Voynich: targets y and d (exploratory). Stand-in for P if P wins 95%+, itself if identity does,
  else mixed; a layout's verdict needs ZL and IT2a to agree.
- Own seeds: Python Random seeded with "1477|<cell label>".

## Tolerances

- Exact counts (unplanted target words), plant rates to two decimals, control outcomes,
  readings and verdicts: exact.
- Win shares and detection shares: 4 x sqrt(SE_t^2 + SE_o^2) + 0.005, SE = sqrt(p(1-p)/400),
  SE_t taken at own SE and own draws. Where either share is 0 or 1 or at 1/401, both SEs are
  sqrt(pbar(1-pbar)/400), pbar = (hits_t + hits_o + 1)/802, hits_t = 400 x printed share.
  If the target's code ran another draw count, that count replaces 400 for SE_t.
- False-alarm count: a cell is an alarm from its share; the count of alarms (printed 0) must lie
  within 4 x sqrt(2 x 25 x pbar(1-pbar)) + 0.5, pbar = 1/52.
- Planted target word counts (they depend on the plant's draw): 4 x sqrt(2 N r(1-r)) + 0.5,
  N = source-letter line-initial words, r = rate.
- Gap mean: 4 x sqrt(2) x sd/sqrt(400) + 0.0005. Gap percentiles: 4 x sqrt(2) x SE + 0.0005, SE
  from 200 bootstrap resamples of own 400 gaps.

## Verdict rows

Deciding: target word counts, plant rates, win shares printed in the two reports (identity and
each named candidate), plant detection shares, false-alarm count, control outcomes, readings,
verdicts, and F443's numbers. Not deciding: the gap mean and percentile columns, which no rule or
logged claim uses; they are checked and reported.

supported: every deciding value matches and the control outcomes and calls follow. refuted: one
fails under the reading fixed above (or the reviewed code's convention for an unstated step), with
a concrete case. undecided: a check cannot run.
