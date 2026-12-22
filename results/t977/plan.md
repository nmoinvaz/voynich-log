# T977: is a Currier B paragraph a vocabulary unit once the page seam stays out of it?

Frozen before any manuscript C is computed. Issue #580. Script: `scripts/t977_par.py`. Seed: `Random(f'977:{label}')`.
Builds on `scripts/t910_par.py` (loader, C, plant, score).

## Rule as filed

See the issue body. In short: B only, ZL3b and IT2a. Pages with at least two paragraphs of at least 10 words. C is the
pooled share of same-type word pairs inside paragraphs. Null: each page's word stream fixed, the order of its paragraph
sizes permuted, 1,000 draws per page set; p = (1 + draws at or above C) / 1,001.

Gate per cell before any manuscript C: 200 homing plants at the .4 share detected at p < .0125 in at least 80%, else
untestable; at most 10% false positives at p < .0125 on 200 worlds of the real stream with size-permuted cuts, else
control-failed; Timm texts: control-failed if 3 or more of 20 reach p < .0125 or their mean D exceeds 1; Latin Bible
running text: control-failed unless at most 3 of 20 starts reach p < .0125; with each paragraph starting a new
chapter: untestable unless at least 16 of 20 do. Verdict per cell: supported if p < .0125; refuted if the 95% upper
bound of the excess below the plant's mean excess in that cell; else undecided. Per reading pair: control-failed,
then untestable, if either cell is; supported if both are; refuted if both are; else undecided with the cells
listed; explained-by-control if B would be supported and at least 10 of 20 Timm texts also reach p < .0125.

## Fixed here, where the filed rule left a choice

- Labels: `READING:B:plant:K`, `READING:B:fp:K`, `READING:B:timm:SEED`, `READING:B:bible_run:K`,
  `READING:B:bible_chap:K`, `READING:B:real`, `READING:B:real_exchange`.
- Plant world: the real pages with words exchanged among each page's paragraphs, then the homing plant, scored
  against 1,000 size-permuted cuts of its own stream. The false-positive world is the real stream with one size
  permutation, scored the same way.
- Timm: the 20 T795 texts poured from their first word in page order into the cell's real paragraph sizes. Mean D
  is the mean over the 20 texts of (C - null mean) / null sd.
- Bible: `dl/bible/Latin.xml`, words are runs of letters, NFC, lowercase, over all 1,189 chapters. Running arm: 20
  random starts, text poured in order into the layout. Chaptered arm: 20 draws; each paragraph takes the first n
  words of its own chapter, chapters drawn without replacement over the layout; a chapter shorter than the
  paragraph continues into the next chapter of the text.
- Status of a cell: control-failed if false positives over 10%, or Timm fails, or the running Bible arm fails;
  else untestable if detection under 80% or the chaptered arm fails; else ok. A cell that is not ok is not scored
  and no manuscript C is computed for it. The explained-by-control arm cannot fire when 3 Timm texts already make
  the cell control-failed; it is kept as filed.
- Upper bound of the excess and the plant excess are defined as in T910. The exchange null is reported beside.

## Order

selftest, margins, checks (Timm and Bible, 4 workers), gate (one process per reading, two at once), score. Score
refuses unless this file matches plan.sha256 and every gate and checks file exists.
