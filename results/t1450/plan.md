# T1450 plan: recount of T422b

Written before any count. Sources read: the issue, results/t422b/t422b.md, T422's task row, F478,
results/t418d/t418d.md, and the docstring (only) at the top of scripts/t422b_stem_squeeze.py, because
the report does not state the rule in full.

## Parse (ZL3b-n.txt)
- Page header gives language ($L). A+B means pages with $L of A or B. Recto or verso from the folio name.
- Paragraph lines: locus type starting with P. Paragraph-final: the line holds <$>. Non-final: it does not.
- Gap line: the line holds <->. <~> is read as a certain space. Other <...> tags and comments are dropped.
- [a:b] takes the first reading. @NNN; is one glyph. ? is kept as a glyph. Empty words are dropped.
- Braces, two loaders, both run: "keep" (letters inside {} kept, committed) and "drop" (deleted, older).
- Words split at . (certain) and , (uncertain). The break at <-> is a gap, not a space.
- Glyph units: ch, sh, cth, ckh, cph, cfh are one glyph; every other character is one.

## Positions (words w1..wn)
- k1m: space before wn, when not a gap. k1s: in each segment ahead of a gap, the space before its last
  word. Both leave out the space after w1.
- k2s: the space before the penultimate word of a segment ahead of a gap. kp: the space after the first
  word of a segment behind a gap. Both also leave out the space after w1.
- k1 (lines without gaps): space before wn, not after w1.
- Reference: non-final paragraph lines. Spaces that are not gaps, touch no word next to a gap (gap
  lines), and touch neither w1 nor w(n-1), wn. Lines with and without gaps both count.

## Statistics
- Strata: page x left word's last glyph (o; any of y n r l m s g; other) x right word length
  (1-2, 3-4, 5+). Mantel-Haenszel OR. CI: 1000 page resamples, 2.5 and 97.5 percentiles.
- n of a position: all its spaces, whether or not the stratum has a reference. Rate: uncertain / n.
- Reading: supported if CI low > 1; refuted if CI high < 1.2; else undecided.
- Recto/verso (from F478, rule not stated): k1m over all non-final paragraph lines, with and without
  gaps, same reference, split by side.
- 5+ last words (F478): the same pool, k1m with last word of 5+ glyphs.
- 68 of 528: k1s strata page x left last glyph x right first glyph x length with a reference space.
- Controls: A+B non-final. Per stratum, shuffle the marks over reference + k1m + k1s. Negative: nothing
  else. Positive: each certain k1m (k1s) space turns uncertain with p = r0/(1-r0), r0 the shuffled rate
  of that position. 200 runs of each, 1000 resamples each; "out of 10" is the first 10, and the share
  over 200 is also given. Seeds fixed in the script.

## Tolerances
- Counts, rates, ORs without resampling: exact to the last printed digit.
- Voynich CI ends: 4*sqrt(2)*SE + half the last digit, SE = SD of that end over 40 repeated 1000-draw
  bootstraps (own and target draws taken equal, 1000, until the code is read).
- Control run OR and CI ends (one run in T422): |T422 - own mean over 200 runs| <=
  4*SD*sqrt(1 + 1/200) + half the last digit, SD = SD of that value over the 200 runs.
- Control counts out of 10: pooled rule, pbar = (hits_target + hits_200 + 1)/(10 + 200 + 2),
  4*sqrt(pbar(1-pbar)(1/10 + 1/200)) on the share, + 0.

## Deciding rows
- Non-final gap lines, A+B, k1m and k1s: reference rate and n, position rate and n, OR, CI ends, reading.
- A and B k1s OR (1.81, .86); recto and verso k1m OR and CI ends.
- Control outcomes: negative supported in at most 1 of 10, positive in at least 8 of 10, k1m and k1s.
- Verdict line: margin holds, stem undecided.
All other rows are reported and do not decide.

## Decision
Supported if every deciding value matches and the control outcomes and both readings follow. Refuted if
one fails under the reviewed code's convention, with the concrete case. Undecided if a check cannot run.
Where the logged values appear only under the older loader, judge under it and report both.
Unstated steps are listed in unstated.csv; after the blind pass is committed the reviewed code's
convention is taken.
