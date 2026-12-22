# T779: do labels and ring starts carry the ch/sh lead-in? (issue #382, exploratory)

![T779](t779.svg)

**Answer.** Labels hold 0 in both readings with both gates passed, so the rule calls them running text, but the intervals are wide (ZL3b
[-0.65, +0.77], IT2a [-0.84, +0.54]) on 30 and 27 counted units. They exclude IT2a's line-start D (+0.69) and include ZL3b's. Ring and
circle starts are untestable: 12 units each, all on pages without a Currier language, 3 and 2 in counted strata, and the prefix plant is
called prefix only 9 and 8 of 20. With the language stratum added, line starts keep D +0.65 and +0.69 and restarts +0.42 and +0.40, with
every interval above 0.

Rule: `plan.md` (committed at `ed86b0b7`, before any gate or observed D). Script `scripts/t779_lead.py`, wrapper `scripts/t779_run.sh`,
graph `scripts/t779_graph.py`. One change to the pool, approved by the coordinator before the commit: language `none` has no running-text
pool under T776's loader, so the paragraph lines of the 10 pages without `$L=` (95 lines, +111 mid-line words) form the `none` pool.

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

## Gates: 20 copies each

| Reading | Unit set | Prefix plant called prefix (need 16) | lexical | below | Lexical plant called lexical (need 16) | prefix (limit 4) | below | Mean D prefix plant | Mean D lexical plant | Testable |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|:---:|
| ZL3b | label | 20 | 0 | 0 | 19 | 1 | 0 | +1.446 | -0.025 | yes |
| ZL3b | ring | 9 | 11 | 0 | 19 | 1 | 0 | +1.235 | +0.587 | no |
| IT2a | label | 20 | 0 | 0 | 20 | 0 | 0 | +1.474 | -0.138 | yes |
| IT2a | ring | 8 | 12 | 0 | 20 | 0 | 0 | +1.033 | +0.236 | no |

## D: unit minus mid-line, mean of log(1 + f(R)) within language, prefix, length and f(chR) strata

| Reading | Unit set | Section | Units (in included strata) | D | 95% interval | Old 0/1 rest-is-a-word, same strata | 95% interval | Call |
|---|---|---|---:|---:|---|---:|---|---|
| ZL3b | label | AB | 61 (30) | +0.027 | [-0.654, +0.766] | -0.064 | [-0.292, +0.110] | lexical |
| ZL3b | label | A | 22 (17) | -0.076 | [-1.046, +0.442] | -0.164 | [-0.406, +0.031] | post hoc |
| ZL3b | label | B | 1 (0) | none in counted strata | | | | post hoc |
| ZL3b | ring | AB | 12 (3) | -0.305 | [-1.148, +1.799] | +0.067 | [+0.000, +0.718] | untestable |
| ZL3b | ring | A | 0 (0) | none in counted strata | | | | post hoc |
| ZL3b | ring | B | 0 (0) | none in counted strata | | | | post hoc |
| IT2a | label | AB | 59 (27) | -0.131 | [-0.841, +0.535] | -0.032 | [-0.283, +0.151] | lexical |
| IT2a | label | A | 21 (16) | -0.233 | [-1.200, +0.514] | -0.109 | [-0.412, +0.161] | post hoc |
| IT2a | label | B | 1 (0) | none in counted strata | | | | post hoc |
| IT2a | ring | AB | 12 (2) | +1.126 | [-0.760, +2.237] | +0.176 | [-0.293, +0.713] | untestable |
| IT2a | ring | A | 0 (0) | none in counted strata | | | | post hoc |
| IT2a | ring | B | 0 (0) | none in counted strata | | | | post hoc |

## Overall call per unit set (both readings; prefix = start, lexical = running text)

| Unit set | ZL3b | IT2a | Overall |
|---|---|---|---|
| label | lexical | lexical | lexical |
| ring | untestable | untestable | untestable |

## Beside: T776 line starts and T778 restarts with the language stratum (no new gates; run after the gates)

| Reading | Unit set | Section | Units (in included strata) | D | 95% interval |
|---|---|---|---:|---:|---|
| ZL3b | linestart | AB | 320 (305) | +0.653 | [+0.440, +0.842] |
| ZL3b | linestart | A | 177 (169) | +0.769 | [+0.592, +0.928] |
| ZL3b | linestart | B | 143 (136) | +0.508 | [+0.096, +0.869] |
| ZL3b | restart | AB | 181 (165) | +0.418 | [+0.112, +0.628] |
| ZL3b | restart | A | 147 (139) | +0.480 | [+0.143, +0.737] |
| ZL3b | restart | B | 34 (26) | +0.087 | [-0.642, +0.492] |
| IT2a | linestart | AB | 311 (300) | +0.692 | [+0.506, +0.898] |
| IT2a | linestart | A | 171 (166) | +0.822 | [+0.633, +0.989] |
| IT2a | linestart | B | 140 (134) | +0.530 | [+0.174, +0.899] |
| IT2a | restart | AB | 190 (173) | +0.396 | [+0.123, +0.610] |
| IT2a | restart | A | 161 (152) | +0.430 | [+0.184, +0.689] |
| IT2a | restart | B | 29 (21) | +0.144 | [-0.763, +0.425] |

## Notes

* Labels: 38 of 61 (ZL3b) and 37 of 59 (IT2a) are on `none` pages, 22 and 21 in A, 1 in B. Only 30 and 27 fall in strata with at least 2
  units and 5 pool units, so the label call rests on few units. The lexical plant's mean D is -0.03 and -0.14, the same place as the
  observed D; a start effect of +0.7 would not sit there, but the intervals do not rule out one of +0.5 in IT2a or +0.7 in ZL3b.
* Rings: the prefix plant lands at +1.2 and +1.0, yet 11 and 12 of 20 copies read lexical, because 3 and 2 counted units give intervals about
  3 wide. The observed D (-0.31, +1.13) is not read.
* Beside: line starts +0.65 [+0.44, +0.84] and +0.69 [+0.51, +0.90]; restarts +0.42 [+0.11, +0.63] and +0.40 [+0.12, +0.61]. T776 and T778
  gave +.75 and +.72 without the language stratum, so the A/B mix explains about 0.1 of the line-start D and 0.3 of the restart D. By language,
  line starts are +0.77 (A) and +0.51 (B) in ZL3b; restarts +0.48 (A) and +0.09 (B, 34 units, interval [-0.64, +0.49]).
* The 0/1 "rest is a word" measure sits at -0.06 and -0.03 for labels, with intervals around 0.

## Beside: T776 line starts and T778 restarts with the language stratum (no new gates; run after the gates)

| Reading | Unit set | Section | Units (in included strata) | D | 95% interval |
|---|---|---|---:|---:|---|
| ZL3b | linestart | AB | 320 (305) | +0.653 | [+0.440, +0.842] |
| ZL3b | linestart | A | 177 (169) | +0.769 | [+0.592, +0.928] |
| ZL3b | linestart | B | 143 (136) | +0.508 | [+0.096, +0.869] |
| ZL3b | restart | AB | 181 (165) | +0.418 | [+0.112, +0.628] |
| ZL3b | restart | A | 147 (139) | +0.480 | [+0.143, +0.737] |
| ZL3b | restart | B | 34 (26) | +0.087 | [-0.642, +0.492] |
| IT2a | linestart | AB | 311 (300) | +0.692 | [+0.506, +0.898] |
| IT2a | linestart | A | 171 (166) | +0.822 | [+0.633, +0.989] |
| IT2a | linestart | B | 140 (134) | +0.530 | [+0.174, +0.899] |
| IT2a | restart | AB | 190 (173) | +0.396 | [+0.123, +0.610] |
| IT2a | restart | A | 161 (152) | +0.430 | [+0.184, +0.689] |
| IT2a | restart | B | 29 (21) | +0.144 | [-0.763, +0.425] |

Post hoc splits and per-stratum counts and means are in `tables.md`. Raw: `score_*.json`, `gate_*.json`, `beside_*.json`, `count.json`.
