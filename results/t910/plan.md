# T910: is a paragraph a vocabulary unit within its page?

Frozen before any real C is computed. Issue #513. Script: `scripts/t910_par.py`. Seed: `Random(f'910:{label}')`.

## Rule as filed

Pages with at least two paragraphs of at least 10 words (P loci, drawing-gap words kept, unreadable words dropped),
Currier A and B separately, in ZL3b and IT2a. C is the pooled share of same-type word pairs inside paragraphs.
Null: per page, rotate the word stream by a random offset and re-cut at the real paragraph sizes, 1,000 draws per
page set. D = (C real - null mean) / null sd. excess = (C real - null mean) / null mean. p is one-sided from the
draws, (1 + draws at or above C) / 1,001.

Gate per cell, committed before any real C: 200 homing plants at the .4 share, detected at p < .0125 in at least
80%, else the cell is untestable. At most 10% false positives at p < .0125 on 200 pure-rotation draws, else the cell
is control-failed.

Verdict per cell: supported if p < .0125. Refuted if the 95% upper bound of the excess is below the plant's excess
in that cell as measured in the gate. Undecided otherwise. Per language (A, B): supported if ZL3b and IT2a both are,
refuted if both are. A cell untestable or control-failed gives the language that word (control-failed first). Else
undecided with the cells listed. explained-by-control if the language would be supported and the Timm placebo
passes in either of its cells.

## Fixed here, where the filed rule left a choice

- Labels: `READING:LANG:plant:K`, `READING:LANG:fp:K`, `READING:LANG:real`, `READING:LANG:real_exchange`,
  `READING:LANG:timm:SEED`.
- Plant world: the real pages with words exchanged among each page's paragraphs (sizes held), then the homing plant
  (each type gets a home paragraph weighted by size; each slot swaps with probability .4 with a token homed in its
  paragraph). Each plant is scored against its own 1,000 rotation draws.
- False-positive world: the real pages rotated once, scored against its own 1,000 rotation draws.
- Plant excess in a cell: mean of (C - null mean) / null mean over the 200 plants.
- 95% upper bound of the excess: (C real + 1.645 null sd - null mean) / null mean.
- Timm placebo: each of the 20 T795 texts is poured, from its first word and in page order, into the cell's real
  paragraph sizes, and scored with the same null and p. A cell's placebo passes when at least 10 of the 20 texts
  have p < .0125.
- The exchange null is reported beside, with 1,000 draws, and gives no verdict.
- Words are types as read, with no stemming. Gap segments are ignored.

## Order

selftest, margins, gate (four cells), placebo, score. Score refuses unless this file matches plan.sha256 and every
gate and placebo file exists.

## Deviations

- The first commit (ae2d07fc) said that a cell failing both gate tests is control-failed. The filed rule gives
  untestable only for plant detection under 80% and control-failed only for null false positives over 10%, so that
  sentence is removed. Detection under 80% with false positives at or under 10% is untestable. False positives over
  10% is control-failed, whatever the detection. No gate row had been read when this was amended.
