# T519: One key per quire

Written before any scoring. Only page headers (`$Q $F $H $I`) and per-page token counts were read. No overlap or
gain was computed on the Voynich or on any control.

## Hypothesis

A 15th-century scribe set his glyph table anew when he took up each new gathering (quire), not each loose sheet.
Two halves of one quire then share a key. Two quires of the same hand and section differ by a glyph substitution.

## Strongest alternative

One global key. Quires differ only by subject, season of writing and chance. A re-keying search gains little
between quires, and what it gains is overfitting that two halves of one quire show as well.

## Units

- Quire = pages sharing `$Q` in ZL3b. Eligible: one `$H` (not `@`), one `$I`, text on at least 8 pages
  (at least 2 leaves per half), and each half of at least 99 tokens (T477's smallest half).
- Halves: the quire's leaves in `$F` order, split into two halves of equal leaf count (the first half of the leaves,
  the second half). A quire with an odd number of text leaves drops its middle leaf. State the split in the report.
- Stratum = hand x section. A between-quire pair needs two quires in one stratum. As in T477, a stratum needs
  at least 3 eligible quires.
- Gate: at least 4 eligible strata units (quires in strata of at least 3). Fewer is untestable, and nothing is scored.

## Measure, controls, decision rule

As T477 (`scripts/t477_one_key_per_sheet.py`, `t386_two_keys.Search`): gain = best mapped overlap minus identity
overlap, permutation-only. Delta = between-quire gain minus within-quire gain. r = Delta observed / Delta planted,
pooled over quires, 95% bootstrap interval from resampling quires within strata.

- Positive control: a planted per-quire permutation must be recovered (g >= .5) in at least 90% of quires.
- Negative control: Latin and Italian Bible poured into the pages in folio order must give r < .25.
- Favored if pooled r >= .5 and the lower bound > 0. Refuted if the upper bound < .5. Otherwise undecided.
- Controls fail: control-failed, Voynich not scored.
- Fewer than 4 strata units: untestable, controls and scoring not run.

## Exploratory (never decisive)

Relaxed eligibility (a quire's majority hand and section), splitting mixed quires by hand, or pages as units are
listed in the report as leads. They are not scored here.
