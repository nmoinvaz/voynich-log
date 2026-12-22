# T737 plan: do the starts of ring and circle texts carry the opening pairs?

Written before any observed seven-pair count, O/E, interval or p for ring and circle loci. Computed before it, and only these: the T721 and T726 reproductions, the fixture, the unit counts by type and page, and the power gate on exchanged data.

## Question

T658's seven opening pairs tie a line's first word to the first word of the line above. They hold at restarts after a plant stem, paired with the restart above (T721, T724), and only thinly among labels (T726, chain null p .40). A ring or circle text is a run of writing begun anew. If a 15th-century scribe starting a run glances at where the previous run began, a ring's first word should pair with the first word of the ring written before it on the same page. If the habit belongs to the left margin of a paragraph, it should not.

ZL's locus order is the transcriber's order of transcription, not a measured position on the page. A pair here is two ring or circle loci listed one after another. It is not one ring standing inside, outside or above another, and no layout claim follows.

## Favors, refutes, abstains

- Favors rings carrying the pairs: seven-pair total above the exchange expectation and above the chain-null expectation, both at p < .05, with the gate passed.
- Refutes: both p >= .05 with the gate passed.
- Mixed: exactly one of the two p < .05.
- Abstains (untestable): the gate detects a 1.37 plant in fewer than 16 of 20 trials. Expected: the unit count is small, so this outcome is plausible and is a result, not a failure.
- Strongest alternative: the scribe's ring-opening words are drawn from a small set (many rings start `o`, `y`, `d`) that matches the seven pairs by chance. The exchange null holds that set fixed within a page; the chain null holds the page's chain classes fixed and permutes only their order.

## Units

- Reading: ZL3b (primary), IT2a (beside, same code).
- Loci come from the IVTFF locus headers `<fNNN.N,MT>` through `t726_labels.load_loci`: M the marker, T the type. Ring and circle loci are the types R (Ri, Ro) and C (Cc). Label (L) and paragraph (P) loci are never units.
- Radius loci: ZL3b and IT2a have none (no R subtype other than i and o). The radius beside-analysis is therefore empty and is reported as such.
- Loci stay in file order on each page.
- A locus's first word: T726's `first_class` (`[a:b]` read as `a`, tags and `{}` removed, comma and `<->` as breaks). The first token must be all `a-z`. A locus whose first token holds `?`, `@NNN;`, digits or other marks has no first glyph. It is dropped and breaks the chain. Their count is reported.
- Class: first glyph of the first word in T658's 12 classes (`t658_screen.classify`).
- Primary chain: the page's R and C loci in file order, any type mixed. L and P loci standing between two ring or circle loci are skipped and do not break the chain. Pair = two consecutive readable units in a chain. Upper = the earlier locus, lower = the later one. Stratum = the page.
- Counts of loci, readable loci, chains, pairs and pages, by type and by page, are printed before the gate.

## Statistic

T721's: the seven pairs (y>o, y>d, o>q, d>q, s>q, q>ch, q>sh), total counted with `t705_break.total`.

1. Exchange null: lower loci exchanged among the page's pairs, 10,000 exchanges, `Random(737)`. Exact expectation from `t705_break.expected`; the simulated mean must agree within four standard errors. p = upper tail (1 + draws at or above) / 10,001. O/E interval: 2,000 whole-page bootstrap draws, `default_rng(737)`, percentiles 2.5 and 97.5.
2. Chain null (T726's lead, fixed here): the classes of each page's chains are pooled and permuted within the page, chain lengths kept, then the seven-pair total over adjacent pairs inside chains is recounted. 10,000 draws, `Random(737)`, p as above, expected total = null mean. Beside: the same permuted strictly inside each chain (no pooling across a page's chains).

## Power gate (run first)

As T721: 20 fresh within-page exchanges of the real ring pairs, each pushed by T708's plant to a total of round(1.37 x exact E). A trial counts when its total has p < .05 against the exchange null. Untestable if fewer than 16 of 20 count. Unplanted exchanges give the false-positive count. Gate on ZL3b and IT2a. No observed count is computed in the gate. The gate covers the exchange null only; the chain null is not gated, and its power is read from the same pair count. If the gate fails, the ring O/E is still printed, labeled descriptive.

## Verdict (ZL3b, primary)

| Verdict | Rule |
|---|---|
| untestable | gate counts fewer than 16 of 20 |
| rings carry it | exchange p < .05 and chain-null p < .05 |
| rings do not | exchange p >= .05 and chain-null p >= .05 |
| mixed | exactly one p < .05 |

IT2a is scored the same way and does not change the ZL3b verdict.

## Beside (descriptive, no verdict; all chosen here, before scoring)

- Same-glyph table: O, E and O/E for each of the 12 classes, rings against T343's line openers on the pages that have ring pairs and on all pages.
- Per-pair O/E for the seven pairs.
- Variants of the units: (a) adjacent only, any L or P locus between two ring loci breaks the chain; (b) same type only (Ri with Ri, Ro with Ro, Cc with Cc), others skipped; (c) starts only, dropping `+` continuation loci (9 Cc) without breaking the chain; (d) by type pair (upper type to lower type) counts.
- Comparison rows from earlier work (loaded from `results/t721`, `results/t726`): post-stem and labels, with their intervals, in the SVG.
- Radius loci: none.

## Reproduction (before scoring)

Through this code, T721's ZL3b post-stem total must come out 49 against 31.4 (452 pairs) and T726's ZL3b label total 39 against 31.7. If either differs, stop and report.

## Fixture and run

A toy IVTFF text checks the parser: R and C units, L and P never units, skipped loci keep the chain, adjacent-only breaks it, an unreadable first token breaks it, page change, `+` dropping, same-type filter, chain-null permutation preserving class counts and chain lengths. Verdict cases and the 16-of-20 threshold are checked. Phases: `fixture`, `repro`, `count`, `gate`, `score`, `report`, `plot`. Four processes at most under nice 10.
