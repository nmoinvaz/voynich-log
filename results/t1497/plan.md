# T1497 plan: recount of T048's next-word repeat screen

Written before any count. Sources read: issue 1100, results/t048_055.md, the T048 row, finding
F057, and the docstrings of the two T048 scripts (scripts/t048_055_genres.py, scripts/compare8.py)
and no code of either. The docstrings give no file, chapter, cut, tokenizer or ratio definition,
and only the band formula: Voynich A-B range widened by 15% of the spread over 14 reference texts.
Also seen while locating Macer, which is not under dl: scripts/t081_first_line_macer.py (not a
T048 file) reads research/2026-11-18-opcheor-paralleles/latin/vers.tsv in voynich-research.
The issue itself discloses that footnotes move the Dioscorides one-off ratio from 1.65 to 0.45.

## Data and parse (blind pass, natural readings)

- Words: lowercase runs of letters. Latin keeps j and v. Greek keeps diacritics.
- Apicius: dl/apicius/apicius1-5.shtml, text of the body without the navigation table.
- Macer: vers.tsv at voynich-research 816e49d8, last column.
- Dioscorides: dl/dioscorides/dioscorides.xml body without note and head, first 30,000 words.
  The same with footnotes kept is also reported.
- Liber iuratus: dl/magic/juratus.htm, visible text, first 30,000 words.
- Bible: dl/bible/Latin.xml verses. Genealogies 1CH 1-9. Census NUM 1, 2, 3, 7, 26. Psalms: the long
  acrostic psalm and the litany, which this Vulgate file numbers PSA 118
  and 135 (Hebrew 119 and 136; fixed before the blind commit). Narrative: first 30,000 words from Genesis 1.
- Voynich: dl/ivtff/ZL3b-n.txt, paragraph lines, Currier A and B apart, comments and markup removed,
  first reading of alternatives, words with unreadable signs dropped, comma splits like a period.

## Measures

- Exact ratio: adjacent identical pairs over the number expected in a random order of the same words.
- One-off ratio: the same for adjacent words at Levenshtein distance 1.
- Excess within 10: share of words with a one-off relative among the previous 10 words, minus the
  mean of that share over 100 shuffles (seed 1).
- In band: both ratios inside the band. The band needs 14 references that the report does not name,
  so the blind pass takes its end points from the report and computes only the Voynich A and B values.

## Tolerances

- Word counts, ratios, band end points and calls: exact to the last printed digit (no draws).
- A value with a draw-based null (excess, or a ratio if the code shuffles): within
  4 sqrt(SE_target^2 + SE_own^2) plus half the last printed digit, with the draw count the code ran
  for the target and our own count for the recount. A share at 0 or 1 takes the pooled SE.
- If the code's seeds are read afterwards, the issue's rule still applies; the tolerance is not changed.

## Deciding rows

Word counts (8), exact ratios (8), one-off ratios (8), excess (8), band end points (4), Voynich
excess A and B (2), in-band calls (8) and the verdict call (no text has both ratios in band).
The "notes" values in F057 are copies of these rows and are checked with them.

## Decision rule

Supported if every deciding value matches and the call follows. Refuted if one fails, with the case.
Undecided if a check cannot run. Unstated steps: after the blind commit the reviewed code's
convention is judged, listed in unstated.csv, with every loader found in the code's history. If the
logged values need the loader as it ran when logged, it is judged and the committed loader's values
are reported beside it.
