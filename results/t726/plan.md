# T726 plan: do labels listed one after another carry the opening pairs?

Written with the power gate (`gate_ZL3b.json`, `gate_IT2a.json`), before any observed seven-pair count, O/E, interval or p for labels. Computed before it: the T721 reproduction, the fixture, the unit counts (pairs and pages), the exact expectation and the plant trials on exchanged data.

## Question

T658's seven opening pairs tie a line's first word to the first word above. T721 found them again after a plant stem (ZL3b: 49 against 31.4 expected). A label is a run of writing the scribe started anew. If the habit belongs to any start of a run, a label should pair with the label written just before it. If it belongs to the left margin of a paragraph, it should not.

ZL's locus order is the transcriber's order, not a measured position on the page. A pair here is two labels listed one after another. It is not two labels standing above one another, and no layout claim follows.

## Units

- Reading: ZL3b (primary), IT2a (beside, same code).
- Loci come from the IVTFF locus headers `<fNNN.N,MT>`: M the marker (`@ + * = ~ &`), T the type. Labels are the types starting with L (L0, La, Lc, Lf, Ln, Lp, Ls, Lt, Lx, Lz). No R (ring, radius), C (circle) or P (paragraph) loci are units.
- Loci stay in file order on each page. Pair = two label loci that are adjacent in the page's locus list (no other locus between them), with the identical type code. Upper = the earlier locus, lower = the later one.
- A label's word: the text with `[a:b]` read as `a`, `<...>` tags and `{}` removed, comma read as a word break, `<->` ignored. The first token must be all `a-z`. A label whose first token holds `?`, `@NNN;`, digits or other marks has no first glyph. It is dropped and breaks the chain. The count of such labels is reported.
- Class: first glyph of the first word in T658's 12 classes (`t658_screen.classify`, glyphs from `vx.glyphs`).
- Stratum: the page (`fNNN[rv][n]`).
- The counts of qualifying pages and pairs are printed before the gate.

## Statistic

T721's code: the seven pairs (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh), total counted with `t705_break.total`. Null: lower labels exchanged among the page's pairs, 10,000 exchanges, `Random(726)`; exact expectation from `t705_break.expected`, and the simulated mean must agree within four standard errors. p = upper tail (1 + draws at or above) / 10,001. O/E interval: 2,000 whole-page bootstrap draws, `default_rng(726)`, percentiles 2.5 and 97.5.

## Power gate (run first)

As T721: 20 fresh within-page exchanges of the real label pairs, each pushed by T708's plant to a total of round(1.37 x exact E). A trial counts when its total has p < .05 against the exchange null. Untestable if fewer than 16 of 20 count. Unplanted exchanges give the false-positive count. Gate on ZL3b and IT2a. No observed count is computed in the gate.

## Reference

The paragraph openers' same-page O/E: T343's line-opener pairs (first word of a paragraph line under the first word of the line above, same page, same paragraph) on the pages that have label pairs, same statistic and exchange null. If that set has fewer than 100 pairs or an expected total under 10, the reference falls back to T343's openers on all ZL3b pages. Both are printed either way, with T721's post-stem O/E (1.56) as a third.

## Verdict (ZL3b, primary)

| Verdict | Rule |
|---|---|
| untestable | gate counts fewer than 16 of 20 |
| labels carry it | total above expectation at p < .05 |
| labels do not | p >= .05 and the O/E interval's upper end lies below the reference O/E |
| mixed | anything else |

IT2a is scored the same way and does not change the ZL3b verdict.

## Beside (descriptive, no verdict)

- Same-glyph table: O, E and O/E for each of the 12 classes, labels against the reference openers.
- Labels against the nearest paragraph line above: every label locus (any L type, readable first word) that has a P-type locus earlier on its page; upper = first glyph class of that line's first word, lower = the label's. Stratum the page, same statistic, same exchange null.
- Per-pair O/E for the seven pairs.

## Exploratory (chosen before scoring, labeled as such in the report)

- Strata of (page, type) instead of page, since different label types on a page can start differently.
- Pairs of any two adjacent label loci, type ignored.
- Pairs of consecutive same-type labels that skip over intervening non-label loci.

None of these changes the verdict.

## Fixture and run

A toy IVTFF text checks the parser: first alternative, tag removal, comma break, dropped first token, adjacency and type rule, page change, the nearest paragraph line, and that paragraph, ring and radius loci are never units. Verdict cases and the 16-of-20 threshold are checked as in T721. Phases: `fixture`, `repro` (T721's ZL3b post-stem 49 against 31.4 through this code), `count`, `gate`, `score`, `report`, `plot`. Four processes at most under nice 10.
