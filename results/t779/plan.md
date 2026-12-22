# T779 plan (issue #382, exploratory)

Written and committed before any gate and before any observed D. The count phase reads units and word counts only, no s values.

## Question

The `ch`/`sh` lead-in sits at line starts (T776) and at restarts after a stem (T778). If it belongs to any fresh start of writing,
labels and the first word of ring and circle texts should show the same commoner rest R; if it belongs to running text they should
match mid-line words.

## Rule (the issue's, with the two specifics marked)

T776's statistic and gates (`results/t776/plan.md`) with Currier language added to the strata.

* Units: labels (type L loci, the first word of the locus) and ring or circle starts (types R and C, first word), each starting `ch`
  or `sh` with a nonempty rest R. The first token must be plain a-z (T737's precedent), else the locus has no unit. All R, C and L
  loci count, continuation markers included.
* Pool: mid-line running-text `ch`/`sh` words (paragraph lines, words 2 to n-1, no gap on either side).
* Strata: language (A, B, none) x prefix (ch, sh) x length of chR (2, 3, 4, 5, 6+) x f(chR) bin (0, 1, 2-4, 5-19, 20+); 150 strata. A
  stratum counts with at least 2 unit and 5 pool units. D is the unit-weighted mean over counted strata of mean s at the unit minus mean
  s in the pool, s = log(1 + f(R)), f = T379's mid-line count on other pages.
* Language: the page's `$L=` header; pages without one are `none`.
* Specific 1 (pool for `none`): T776's loader drops pages without `$L=`, so `none` would have no pool. The paragraph lines of those
  pages (95 lines on 10 pages, +111 mid-line words) are added to the `none` pool only. f(x) counts and the A and B pools are T776's.
  Sent to the coordinator before this commit and approved by the coordinator.
* Specific 2 (plants): a plant draws from the pool of the unit's own language (prefix plant: R from mid-line tokens of length len-1;
  lexical plant: a whole mid-line `ch`/`sh` word of the same prefix and length). A unit whose language has no candidate stays as it is.
* Interval: 2,000 page bootstraps, `default_rng(779)`, one resampling matrix per reading and unit set. 20 copies per plant
  (`default_rng(779*1000 + i)`, lexical `779*1000 + 100 + i`). Gates: (a) prefix plant called prefix at least 16 of 20; (b) lexical plant
  called lexical at least 16 of 20 and prefix at most 4. The gate reads no observed s.
* Calls, per unit set: `start` (script: prefix) if both readings' intervals lie above 0; `running text` (script: lexical) only if both
  hold 0 with the gates passed; else mixed; untestable if either reading fails a gate. A unit set that fails on too few units is
  reported untestable and the other goes on. Labels and ring starts are scored separately.
* Beside, labeled, run after the gates are committed and with no new gates: T776's line starts and T778's restarts rescored with the
  language stratum (ZL3b and IT2a; GC2a is not rescored). A and B sections are post hoc.

## Code

`scripts/t779_lead.py` is `t778_restart.py` with the language stratum, a locus loader for labels and rings (`loci_of`, T726's locus
regex), language-matched plants, and a gate and score per unit set. Fixture checks: leave-page-out counts; restart and line-start
units by language on a hand corpus; the gap-adjacent pool rule; strata keys with language; locus parsing from a sample; the D statistic
against a brute-force mean; calls and gate thresholds; synthetic prefix and lexical corpora with A and B pages; both plants keeping
language and length. Mutations lowgate, nostrat, nolen, nolang, noleave, dflip, gateb, swapplant and adjacent each fail it
(`fixture_--mutate=*.log`).

## Counts (no s values)

Labels: ZL3b 61 units (A 22, B 1, none 38), 30 in counted strata; IT2a 59 units (21, 1, 37), 27. Ring and circle starts: 12 units each, all
on pages without `$L=`; 3 and 2 in counted strata. Labels and rings are few, and the gates decide whether they can be called. Beside:
line starts 320 and 311 units (305 and 300 in counted strata), restarts 181 and 190 (165 and 173).

## Units, mid-line pool and strata with both classes (before any observed D)

| Reading | Unit set | Units | A | B | none | Mid-line pool | Pages | Strata included | Units in included strata |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | label | 61 | 22 | 1 | 38 | 7271 | 216 | 9 | 30 |
| ZL3b | ring | 12 | 0 | 0 | 12 | 7271 | 209 | 1 | 3 |
| ZL3b | linestart | 320 | 177 | 143 | 0 | 7271 | 205 | 49 | 305 |
| ZL3b | restart | 181 | 147 | 34 | 0 | 7271 | 205 | 31 | 165 |
| IT2a | label | 59 | 21 | 1 | 37 | 7226 | 217 | 7 | 27 |
| IT2a | ring | 12 | 0 | 0 | 12 | 7226 | 210 | 1 | 2 |
| IT2a | linestart | 311 | 171 | 140 | 0 | 7226 | 206 | 51 | 300 |
| IT2a | restart | 190 | 161 | 29 | 0 | 7226 | 206 | 33 | 173 |

Loci in the readings:

| Reading | Label loci | Readable first token | Ring and circle loci | Readable first token |
|---|---:|---:|---:|---:|
| ZL3b | 892 | 860 | 214 | 209 |
| IT2a | 882 | 863 | 214 | 212 |

## Unit / mid-line pool per language, prefix, length and f(chR) bin (before any observed D)

**ZL3b label, language A**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 1 | 0 / 3 | 0 / 0 | 0 / 9 | 0 / 139 |
| ch | 3 | 0 / 7 | 0 / 9 | 0 / 8 | 0 / 39 | 4 / 599 |
| ch | 4 | 1 / 29 | 0 / 21 | 2 / 35 | 0 / 50 | 2 / 284 |
| ch | 5 | 1 / 54 | 0 / 21 | 2 / 38 | 0 / 77 | 1 / 54 |
| ch | 6+ | 7 / 91 | 0 / 34 | 0 / 27 | 0 / 32 | 0 / 21 |
| sh | 2 | 0 / 0 | 0 / 0 | 0 / 2 | 0 / 1 | 0 / 123 |
| sh | 3 | 0 / 5 | 0 / 3 | 0 / 7 | 0 / 11 | 0 / 229 |
| sh | 4 | 0 / 14 | 0 / 8 | 0 / 12 | 0 / 24 | 1 / 121 |
| sh | 5 | 0 / 35 | 1 / 11 | 0 / 23 | 0 / 24 | 0 / 15 |
| sh | 6+ | 0 / 41 | 0 / 4 | 0 / 22 | 0 / 8 | 0 / 0 |

**ZL3b label, language B**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 2 | 0 / 2 | 0 / 3 | 0 / 10 | 0 / 63 |
| ch | 3 | 0 / 13 | 0 / 5 | 0 / 11 | 0 / 41 | 0 / 747 |
| ch | 4 | 0 / 38 | 0 / 35 | 0 / 32 | 0 / 140 | 0 / 956 |
| ch | 5 | 0 / 56 | 0 / 27 | 0 / 85 | 0 / 121 | 0 / 159 |
| ch | 6+ | 1 / 166 | 0 / 34 | 0 / 74 | 0 / 90 | 0 / 41 |
| sh | 2 | 0 / 2 | 0 / 4 | 0 / 0 | 0 / 4 | 0 / 47 |
| sh | 3 | 0 / 11 | 0 / 4 | 0 / 8 | 0 / 60 | 0 / 403 |
| sh | 4 | 0 / 27 | 0 / 15 | 0 / 30 | 0 / 77 | 0 / 658 |
| sh | 5 | 0 / 41 | 0 / 21 | 0 / 38 | 0 / 51 | 0 / 102 |
| sh | 6+ | 0 / 107 | 0 / 26 | 0 / 25 | 0 / 23 | 0 / 0 |

**ZL3b label, language none**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 0 | 0 / 1 | 0 / 0 | 0 / 0 | 1 / 2 |
| ch | 3 | 0 / 1 | 0 / 0 | 1 / 0 | 2 / 0 | 3 / 15 |
| ch | 4 | 2 / 2 | 0 / 3 | 1 / 1 | 2 / 2 | 0 / 11 |
| ch | 5 | 4 / 2 | 2 / 2 | 0 / 3 | 2 / 1 | 0 / 0 |
| ch | 6+ | 6 / 7 | 1 / 0 | 2 / 6 | 0 / 1 | 0 / 1 |
| sh | 2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 2 |
| sh | 3 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 14 |
| sh | 4 | 0 / 1 | 0 / 0 | 0 / 3 | 1 / 5 | 2 / 6 |
| sh | 5 | 0 / 1 | 1 / 1 | 2 / 3 | 0 / 0 | 0 / 3 |
| sh | 6+ | 1 / 3 | 1 / 1 | 0 / 1 | 0 / 2 | 0 / 0 |

**ZL3b ring, language A**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 1 | 0 / 3 | 0 / 0 | 0 / 9 | 0 / 139 |
| ch | 3 | 0 / 7 | 0 / 9 | 0 / 8 | 0 / 39 | 0 / 599 |
| ch | 4 | 0 / 29 | 0 / 21 | 0 / 35 | 0 / 50 | 0 / 284 |
| ch | 5 | 0 / 54 | 0 / 21 | 0 / 38 | 0 / 77 | 0 / 54 |
| ch | 6+ | 0 / 91 | 0 / 34 | 0 / 27 | 0 / 32 | 0 / 21 |
| sh | 2 | 0 / 0 | 0 / 0 | 0 / 2 | 0 / 1 | 0 / 123 |
| sh | 3 | 0 / 5 | 0 / 3 | 0 / 7 | 0 / 11 | 0 / 229 |
| sh | 4 | 0 / 14 | 0 / 8 | 0 / 12 | 0 / 24 | 0 / 121 |
| sh | 5 | 0 / 35 | 0 / 11 | 0 / 23 | 0 / 24 | 0 / 15 |
| sh | 6+ | 0 / 41 | 0 / 4 | 0 / 22 | 0 / 8 | 0 / 0 |

**ZL3b ring, language B**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 2 | 0 / 2 | 0 / 3 | 0 / 10 | 0 / 63 |
| ch | 3 | 0 / 13 | 0 / 5 | 0 / 11 | 0 / 41 | 0 / 747 |
| ch | 4 | 0 / 38 | 0 / 35 | 0 / 32 | 0 / 140 | 0 / 956 |
| ch | 5 | 0 / 56 | 0 / 27 | 0 / 85 | 0 / 121 | 0 / 159 |
| ch | 6+ | 0 / 166 | 0 / 34 | 0 / 74 | 0 / 90 | 0 / 41 |
| sh | 2 | 0 / 2 | 0 / 4 | 0 / 0 | 0 / 4 | 0 / 47 |
| sh | 3 | 0 / 11 | 0 / 4 | 0 / 8 | 0 / 60 | 0 / 403 |
| sh | 4 | 0 / 27 | 0 / 15 | 0 / 30 | 0 / 77 | 0 / 658 |
| sh | 5 | 0 / 41 | 0 / 21 | 0 / 38 | 0 / 51 | 0 / 102 |
| sh | 6+ | 0 / 107 | 0 / 26 | 0 / 25 | 0 / 23 | 0 / 0 |

**ZL3b ring, language none**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 0 | 0 / 1 | 0 / 0 | 0 / 0 | 0 / 2 |
| ch | 3 | 0 / 1 | 0 / 0 | 0 / 0 | 0 / 0 | 3 / 15 |
| ch | 4 | 0 / 2 | 0 / 3 | 0 / 1 | 0 / 2 | 1 / 11 |
| ch | 5 | 0 / 2 | 1 / 2 | 2 / 3 | 0 / 1 | 0 / 0 |
| ch | 6+ | 1 / 7 | 0 / 0 | 1 / 6 | 0 / 1 | 0 / 1 |
| sh | 2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 2 |
| sh | 3 | 0 / 1 | 0 / 1 | 1 / 1 | 0 / 1 | 0 / 14 |
| sh | 4 | 0 / 1 | 0 / 0 | 0 / 3 | 0 / 5 | 0 / 6 |
| sh | 5 | 0 / 1 | 0 / 1 | 0 / 3 | 0 / 0 | 0 / 3 |
| sh | 6+ | 2 / 3 | 0 / 1 | 0 / 1 | 0 / 2 | 0 / 0 |

**IT2a label, language A**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 0 | 0 / 3 | 0 / 0 | 0 / 9 | 0 / 124 |
| ch | 3 | 0 / 8 | 0 / 4 | 0 / 5 | 0 / 44 | 3 / 597 |
| ch | 4 | 1 / 36 | 1 / 16 | 0 / 29 | 0 / 50 | 2 / 283 |
| ch | 5 | 2 / 53 | 0 / 22 | 2 / 40 | 0 / 69 | 1 / 51 |
| ch | 6+ | 7 / 95 | 0 / 30 | 0 / 29 | 0 / 27 | 0 / 19 |
| sh | 2 | 0 / 1 | 0 / 0 | 0 / 1 | 0 / 0 | 0 / 128 |
| sh | 3 | 0 / 4 | 0 / 6 | 0 / 8 | 0 / 9 | 0 / 229 |
| sh | 4 | 0 / 12 | 0 / 8 | 0 / 12 | 0 / 36 | 1 / 113 |
| sh | 5 | 0 / 31 | 1 / 16 | 0 / 19 | 0 / 28 | 0 / 16 |
| sh | 6+ | 0 / 35 | 0 / 10 | 0 / 14 | 0 / 14 | 0 / 0 |

**IT2a label, language B**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 2 | 0 / 0 | 0 / 6 | 0 / 11 | 0 / 57 |
| ch | 3 | 0 / 15 | 0 / 5 | 0 / 11 | 0 / 48 | 0 / 740 |
| ch | 4 | 0 / 42 | 0 / 28 | 0 / 30 | 0 / 132 | 0 / 948 |
| ch | 5 | 0 / 65 | 0 / 31 | 0 / 82 | 0 / 132 | 0 / 147 |
| ch | 6+ | 1 / 166 | 0 / 36 | 0 / 65 | 0 / 90 | 0 / 35 |
| sh | 2 | 0 / 2 | 0 / 0 | 0 / 8 | 0 / 0 | 0 / 50 |
| sh | 3 | 0 / 7 | 0 / 5 | 0 / 6 | 0 / 58 | 0 / 412 |
| sh | 4 | 0 / 30 | 0 / 17 | 0 / 19 | 0 / 105 | 0 / 649 |
| sh | 5 | 0 / 41 | 0 / 22 | 0 / 31 | 0 / 49 | 0 / 102 |
| sh | 6+ | 0 / 111 | 0 / 24 | 0 / 28 | 0 / 23 | 0 / 0 |

**IT2a label, language none**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 2 |
| ch | 3 | 0 / 1 | 0 / 0 | 0 / 0 | 1 / 0 | 5 / 17 |
| ch | 4 | 1 / 1 | 1 / 1 | 0 / 1 | 3 / 3 | 1 / 11 |
| ch | 5 | 2 / 1 | 2 / 3 | 0 / 4 | 2 / 1 | 1 / 0 |
| ch | 6+ | 6 / 7 | 1 / 0 | 0 / 4 | 0 / 2 | 0 / 1 |
| sh | 2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 1 / 2 |
| sh | 3 | 0 / 3 | 0 / 0 | 1 / 2 | 1 / 1 | 0 / 13 |
| sh | 4 | 0 / 1 | 0 / 0 | 0 / 2 | 1 / 5 | 1 / 5 |
| sh | 5 | 0 / 2 | 0 / 0 | 2 / 2 | 0 / 1 | 0 / 3 |
| sh | 6+ | 2 / 3 | 1 / 1 | 0 / 3 | 0 / 1 | 0 / 0 |

**IT2a ring, language A**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 0 | 0 / 3 | 0 / 0 | 0 / 9 | 0 / 124 |
| ch | 3 | 0 / 8 | 0 / 4 | 0 / 5 | 0 / 44 | 0 / 597 |
| ch | 4 | 0 / 36 | 0 / 16 | 0 / 29 | 0 / 50 | 0 / 283 |
| ch | 5 | 0 / 53 | 0 / 22 | 0 / 40 | 0 / 69 | 0 / 51 |
| ch | 6+ | 0 / 95 | 0 / 30 | 0 / 29 | 0 / 27 | 0 / 19 |
| sh | 2 | 0 / 1 | 0 / 0 | 0 / 1 | 0 / 0 | 0 / 128 |
| sh | 3 | 0 / 4 | 0 / 6 | 0 / 8 | 0 / 9 | 0 / 229 |
| sh | 4 | 0 / 12 | 0 / 8 | 0 / 12 | 0 / 36 | 0 / 113 |
| sh | 5 | 0 / 31 | 0 / 16 | 0 / 19 | 0 / 28 | 0 / 16 |
| sh | 6+ | 0 / 35 | 0 / 10 | 0 / 14 | 0 / 14 | 0 / 0 |

**IT2a ring, language B**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 2 | 0 / 0 | 0 / 6 | 0 / 11 | 0 / 57 |
| ch | 3 | 0 / 15 | 0 / 5 | 0 / 11 | 0 / 48 | 0 / 740 |
| ch | 4 | 0 / 42 | 0 / 28 | 0 / 30 | 0 / 132 | 0 / 948 |
| ch | 5 | 0 / 65 | 0 / 31 | 0 / 82 | 0 / 132 | 0 / 147 |
| ch | 6+ | 0 / 166 | 0 / 36 | 0 / 65 | 0 / 90 | 0 / 35 |
| sh | 2 | 0 / 2 | 0 / 0 | 0 / 8 | 0 / 0 | 0 / 50 |
| sh | 3 | 0 / 7 | 0 / 5 | 0 / 6 | 0 / 58 | 0 / 412 |
| sh | 4 | 0 / 30 | 0 / 17 | 0 / 19 | 0 / 105 | 0 / 649 |
| sh | 5 | 0 / 41 | 0 / 22 | 0 / 31 | 0 / 49 | 0 / 102 |
| sh | 6+ | 0 / 111 | 0 / 24 | 0 / 28 | 0 / 23 | 0 / 0 |

**IT2a ring, language none**

| Prefix | Length | f=0 | f=1 | f 2-4 | f 5-19 | f 20+ |
|---|---|---|---|---|---|---|
| ch | 2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 2 |
| ch | 3 | 0 / 1 | 1 / 0 | 0 / 0 | 0 / 0 | 2 / 17 |
| ch | 4 | 0 / 1 | 0 / 1 | 0 / 1 | 0 / 3 | 1 / 11 |
| ch | 5 | 0 / 1 | 2 / 3 | 1 / 4 | 0 / 1 | 0 / 0 |
| ch | 6+ | 1 / 7 | 0 / 0 | 1 / 4 | 0 / 2 | 0 / 1 |
| sh | 2 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 0 | 0 / 2 |
| sh | 3 | 0 / 3 | 0 / 0 | 1 / 2 | 0 / 1 | 0 / 13 |
| sh | 4 | 0 / 1 | 0 / 0 | 0 / 2 | 0 / 5 | 0 / 5 |
| sh | 5 | 0 / 2 | 0 / 0 | 0 / 2 | 0 / 1 | 0 / 3 |
| sh | 6+ | 2 / 3 | 0 / 1 | 0 / 3 | 0 / 1 | 0 / 0 |
