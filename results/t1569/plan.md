# T1569 plan: recount of T099 and T100

Written before any outcome measure was computed. Read so far: the issue, results/t095_100.md,
results/t054.md, results/t062.md, the T054, T062, T099 and T100 rows, F096, F097, and the
docstrings of the three task scripts and the shared loader (printed to their closing quotes).
Chant counts (chants, units, line and bar breaks) were explored by scripts/t1569_explore*.py
to find the reported sample. No filter tried gives the reported 1,659 chants and 27,778 words.

## Parse steps (blind first pass)

- Chant: dl/cantus/csv/chant.csv, rows with volpiano starting '1', without '6------6', whose
  melody word count equals the text word count. 1,659 of them drawn with seed 0 (the sample is
  unstated). Note letters only. Words split at 3 or more hyphens, syllables at 2 or more, neumes
  at 1 or more. A page is one chant.
- Voynich: ZL3b-n.txt paragraph loci, Currier A and B by page. Comments and <> marks removed,
  first reading of [x:y], braces dropped and letters kept, words split at '.' and ',', words
  with '?' dropped, only a-z kept. A page is one manuscript page.
- Timm: non-# lines of timm_generated_text.txt, whitespace words, pages of 200 words.
- Languages: dl/bible Latin, Italian, German, Finnish, Vietnamese verse text, lower case,
  letter runs, first 30,000 words, pages of 200 words.
- Near-variant share: share of all units with a unit at edit distance exactly 1 among the
  previous 10 units of the same page. Excess = share minus mean share over within-page shuffles.
- Bunching: types with 5 to 99 tokens in the text. Pages cut into blocks of 8 units. Share of
  such tokens whose type occurred earlier in the same block. Ratio = share / mean shuffled share.
- 200 shuffles, seed 1.

## Tolerance

- Exact rows (chant count, unit counts per text): equal.
- Excess and ratio rows are draw-based: |target - own| <= 4 * sqrt(SE_t^2 + SE_o^2) + half the
  last printed digit (0.05 point for excess, 0.005 for ratio). SE = sd of one shuffle draw
  (mine) / sqrt(draws), with the target's draw count (read from its code after the blind pass)
  for SE_t and mine for SE_o. For a ratio the sd is scaled by ratio / mean share.
- A value that depends on set order is judged by its spread over hash seeds 0 to 4.

## Deciding rows

Chant count; unit counts of the 11 texts; near-variant excess of the 11 texts; bunching ratio of
the 11 texts (Voynich A, B, Timm, five languages, chant word, syllable, neume).

## Gates and calls

- T099: chant repeats like the Voynich if any chant coding is >= +1.2%; language-like if all
  are <= +0.5%.
- T100: chant bunches like the Voynich if any coding is >= 1.19; not if all are <= 1.12.

## Decision

supported: every deciding value matches and both calls follow. refuted: a deciding value fails,
with the concrete case. undecided: a check cannot run. Where a step is unstated, the reviewed
code's convention is taken after the blind pass is committed, listed in unstated.csv, and the
numbers are judged under it.
