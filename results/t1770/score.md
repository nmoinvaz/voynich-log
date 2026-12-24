# T1770 score

| Finding | Outcome |
|---|---|
| F426 | unchanged |
| F525 | unchanged |
| F408 | unchanged |
| F412 | unchanged |
| F413 | unchanged |
| F421 | unchanged |
| F435 | unchanged |
| F519 | unchanged |
| F364 | unchanged |
| F362 | changed |
| F363 | unchanged |

Positive control: pass. Verdict under the plan's rule: **supported**.

## Replay and byte check

| File | Old reader = committed | Fixed seed 0 twice identical | Fixed seeds that differ from seed 0 |
|---|---|---|---|
| t402.md | byte-identical | yes | none |
| t441a_controls.md | byte-identical | yes | none |
| t441a.md | byte-identical | yes | none |
| t392.md | byte-identical | yes | none |
| t394.md | byte-identical | yes | none |
| t398.md | byte-identical | yes | none |
| t411.md | byte-identical | yes | none |
| t443.md | byte-identical | yes | none |
| t360.md | byte-identical | yes | none |
| t351/t351.md | byte-identical | yes | one seed |
| t359.md | byte-identical | yes | one seed |

## Calls

| Finding | Call | Committed | Old reader | Fixed reader | Changed |
|---|---|---|---|---|---|
| F426 | Languages without final forms | falls short | falls short | falls short | no |
| F426 | Gibberish samples (Gaskell & Bowern) | falls short | falls short | falls short | no |
| F426 | Timm & Schinner generator | falls short | falls short | falls short | no |
| F426 | Naibbe verbose cipher | falls short | falls short | falls short | no |
| F426 | Latin with dyslexic-style errors | falls short | falls short | falls short | no |
| F426 | positive control | pass | pass | pass | no |
| F426 | sanity | pass | pass | pass | no |
| F525 | ZL verdict | none reaches | none reaches | none reaches | no |
| F525 | IT2a verdict | none reaches | none reaches | none reaches | no |
| F525 | overall | none reaches | none reaches | none reaches | no |
| F525 | sanity | pass | pass | pass | no |
| F408 | full control | FAIL | FAIL | FAIL | no |
| F408 | core control | FAIL | FAIL | FAIL | no |
| F412 | Part 1 | cannot reach | cannot reach | cannot reach | no |
| F413 | H full control | pass | pass | pass | no |
| F413 | H core control | pass | pass | pass | no |
| F413 | M full control | pass | pass | pass | no |
| F413 | M core control | pass | pass | pass | no |
| F413 | A midline | undecided | undecided | undecided | no |
| F413 | A core | undecided | undecided | undecided | no |
| F413 | B midline | undecided | undecided | undecided | no |
| F413 | B core | undecided | undecided | undecided | no |
| F421 | control | FAIL | FAIL | FAIL | no |
| F421 | verdict | control-failed | control-failed | control-failed | no |
| F435 | control | pass | pass | pass | no |
| F435 | frequency key, A | no language appears | no language appears | no language appears | no |
| F435 | frequency key, B | no language appears | no language appears | no language appears | no |
| F435 | shape key, A | no language appears | no language appears | no language appears | no |
| F435 | shape key, B | no language appears | no language appears | no language appears | no |
| F519 | controls | pass | pass | pass | no |
| F519 | verdict | refuted | refuted | refuted | no |
| F519 | ZL reading | refuted | refuted | refuted | no |
| F519 | IT2a reading | refuted | refuted | refuted | no |
| F364 | starts agree (>= .8) | no | no | no | no |
| F364 | starts agree under .5 | yes | yes | yes | no |
| F364 | ratio test | pass | pass | pass | no |
| F364 | verdict | refuted: the Arabic candidate is not a decode | refuted: the Arabic candidate is not a decode | refuted: the Arabic candidate is not a decode | no |
| F362 | verdict | candidate decode: inspect the text before any claim | candidate decode: inspect the text before any claim | refuted: no solvable pair reaches half its control's gain with a 0.2 lead | yes |
| F363 | verdict | candidate stands: the Voynich gains more than generated text under the Arabic model; next, read the decode | candidate stands: the Voynich gains more than generated text under the Arabic model; next, read the decode | candidate stands: the Voynich gains more than generated text under the Arabic model; next, read the decode | no |

## Deciding values

| Finding | Value | Committed | Old reader | Fixed reader, seed 0 |
|---|---|---|---|---|
| F426 | Languages without final forms | 0 of 79 at or above V | 0 of 79 at or above V | 0 of 79 at or above V |
| F426 | Gibberish samples (Gaskell & Bowern) | 0 of 34 at or above V | 0 of 34 at or above V | 0 of 34 at or above V |
| F426 | Timm & Schinner generator | 0 of 1 at or above V | 0 of 1 at or above V | 0 of 1 at or above V |
| F426 | Naibbe verbose cipher | 0 of 1 at or above V | 0 of 1 at or above V | 0 of 1 at or above V |
| F426 | Latin with dyslexic-style errors | 0 of 1 at or above V | 0 of 1 at or above V | 0 of 1 at or above V |
| F426 | V | 0.777 | 0.777 | 0.777 |
| F426 | median and top five | median 0.365; highest Malagasy 0.579, Ewe-NT 0.568, Cabecar-NT 0.540, Lukpa-NT 0.537, Aukan-NT 0.527 | median 0.365; highest Malagasy 0.579, Ewe-NT 0.568, Cabecar-NT 0.540, Lukpa-NT 0.537, Aukan-NT 0.527 | median 0.361; highest Malagasy 0.579, Ewe-NT 0.542, Aukan-NT 0.527, Lukpa-NT 0.524, Uma-NT 0.496 |
| F426 | Greek | 0.522 | 0.522 | 0.519 |
| F426 | Hebrew | 0.518 | 0.518 | 0.518 |
| F426 | sanity | +0.095 | +0.095 | +0.094 |
| F525 | ZL V, T, reaching | V = 0.774, T = 2,537 (bar .75 T = 1,902). Reaching: none | V = 0.774, T = 2,537 (bar .75 T = 1,902). Reaching: none | V = 0.774, T = 2,537 (bar .75 T = 1,902). Reaching: none |
| F525 | IT2a V, T, reaching | V = 0.774, T = 2,681 (bar .75 T = 2,011). Reaching: none | V = 0.774, T = 2,681 (bar .75 T = 2,011). Reaching: none | V = 0.774, T = 2,681 (bar .75 T = 2,011). Reaching: none |
| F525 | Korean blocks positional MF, TPK | 0.831 / 510 | 0.831 / 510 | 0.831 / 510 |
| F408 | full own first / top 3 | 77% / 86% | 77% / 86% | 79% / 86% |
| F408 | core own first / top 3 | 62% / 71% | 62% / 71% | 63% / 72% |
| F412 | lowest median h2 | 2.980 (German) | 2.980 (German) | 2.980 (German) |
| F412 | highest Voynich h2 | 2.324 | 2.324 | 2.324 |
| F413 | H full | first 100%, top 3 100%, q95 0.158, max 0.224, margin 0.105 | first 100%, top 3 100%, q95 0.158, max 0.224, margin 0.105 | first 100%, top 3 100%, q95 0.115, max 0.224, margin 0.110 |
| F413 | H core | first 96%, top 3 99%, q95 0.130, max 0.196, margin 0.051 | first 96%, top 3 99%, q95 0.130, max 0.196, margin 0.051 | first 96%, top 3 99%, q95 0.129, max 0.187, margin 0.053 |
| F413 | M full | first 92%, top 3 92%, q95 0.287, max 0.533, margin 0.123 | first 92%, top 3 92%, q95 0.287, max 0.533, margin 0.123 | first 95%, top 3 96%, q95 0.241, max 0.485, margin 0.120 |
| F413 | M core | first 92%, top 3 94%, q95 0.191, max 0.403, margin 0.073 | first 92%, top 3 94%, q95 0.191, max 0.403, margin 0.073 | first 91%, top 3 95%, q95 0.159, max 0.438, margin 0.075 |
| F413 | ZL A midline | French 0.186, Spanish 0.203 | French 0.186, Spanish 0.203 | French 0.186, Spanish 0.203 |
| F413 | ZL A core | French 0.113, Syriac-NT 0.126 | French 0.113, Syriac-NT 0.126 | French 0.113, Syriac-NT 0.126 |
| F413 | ZL B midline | Lithuanian 0.283, Italian 0.309 | Lithuanian 0.283, Italian 0.309 | Lithuanian 0.283, Italian 0.309 |
| F413 | ZL B core | Cabecar-NT 0.183, Romani-NT 0.183 | Cabecar-NT 0.183, Romani-NT 0.183 | Cabecar-NT 0.167, Romani-NT 0.183 |
| F413 | IT A midline | French 0.201, Esperanto 0.210 | French 0.201, Esperanto 0.210 | French 0.201, Esperanto 0.210 |
| F413 | IT A core | French 0.116, Syriac-NT 0.131 | French 0.116, Syriac-NT 0.131 | French 0.116, Syriac-NT 0.131 |
| F413 | IT B midline | Lithuanian 0.287, Quichua-NT 0.325 | Lithuanian 0.287, Quichua-NT 0.325 | Lithuanian 0.287, Quichua-NT 0.325 |
| F413 | IT B core | Romani-NT 0.178, Croatian 0.182 | Romani-NT 0.178, Croatian 0.182 | Cabecar-NT 0.166, Romani-NT 0.178 |
| F421 | kept | 68 of 78 | 68 of 78 | 69 of 78 |
| F421 | fit forward | Achuar-NT, Creole, Dinka-NT, Estonian-PART, Indonesian, Lithuanian, Paite, Portuguese, Shuar-NT, Somali, Tagalog, Turkish, Vietnamese | Achuar-NT, Creole, Dinka-NT, Estonian-PART, Indonesian, Lithuanian, Paite, Portuguese, Shuar-NT, Somali, Tagalog, Turkish, Vietnamese | Achuar-NT, Creole, Dinka-NT, Estonian-PART, Indonesian, Lithuanian, Paite, Portuguese, Shuar-NT, Somali, Tagalog, Turkish, Vietnamese |
| F421 | fit backwards | none | none | none |
| F435 | control | 8 of 10 | 8 of 10 | 8 of 10 |
| F435 | bar | 0.909 | 0.909 | 0.909 |
| F435 | frequency key, A | ZL Russian 1.13, IT2a Russian 1.14; bar 0.91 | ZL Russian 1.13, IT2a Russian 1.14; bar 0.91 | ZL Russian 1.13, IT2a Russian 1.14; bar 0.91 |
| F435 | frequency key, B | ZL Croatian 1.10, IT2a Croatian 1.09; bar 0.91 | ZL Croatian 1.10, IT2a Croatian 1.09; bar 0.91 | ZL Croatian 1.10, IT2a Croatian 1.09; bar 0.91 |
| F435 | shape key, A | ZL Slovak 1.55, IT2a Slovak 1.55; bar 0.91 | ZL Slovak 1.55, IT2a Slovak 1.55; bar 0.91 | ZL Slovak 1.55, IT2a Slovak 1.55; bar 0.91 |
| F435 | shape key, B | ZL Czech 1.58, IT2a Czech 1.57; bar 0.91 | ZL Czech 1.58, IT2a Czech 1.57; bar 0.91 | ZL Czech 1.58, IT2a Czech 1.57; bar 0.91 |
| F519 | lowest natural R | 0.873 | 0.873 | 0.873 |
| F519 | strong plant R | 0.741 | 0.741 | 0.741 |
| F519 | ZL R | 0.873 (0.872, 0.875) | 0.873 (0.872, 0.875) | 0.873 (0.872, 0.875) |
| F519 | IT2a R | 0.864 (0.862, 0.866) | 0.864 (0.862, 0.866) | 0.864 (0.862, 0.866) |
| F364 | mean agreement | 0.31 | 0.31 | 0.31 |
| F364 | Voynich ratio | 1.48 | 1.48 | 1.46 |
| F364 | control ratio | 2.35 | 2.35 | 2.36 |
| F362 | best | B 200 Arabic 1.11, next 0.20 | B 200 Arabic 1.11, next 0.20 | B 200 Croatian 0.20, next 0.19 |
| F362 | solvable controls | 30 of 32 | 30 of 32 | 30 of 32 |
| F362 | Arabic B 200 gain, control, share | +0.0832, +0.0750, 1.11 | +0.0832, +0.0750, 1.11 | absent |
| F362 | Arabic A 200 gain, control, share | +0.0168, +0.0750, 0.22 | +0.0168, +0.0750, 0.22 | absent |
| F362 | Arabic control recovered, 100 / 200 merges (solvable >= 60%) | 37% / 88% | 37% / 88% | 1% / 36% |
| F362 | Turkish control recovered, 100 / 200 merges | 0% / 97% | 0% / 97% | 96% / 97% |
| F363 | Voynich B mean gain | +0.0584 | +0.0584 | +0.0564 |
| F363 | generated gains | +0.0099, +0.0231, +0.0197 | +0.0099, +0.0231, +0.0197 | +0.0102, +0.0185, +0.0262 |

## Later users of T402's table (descriptive)

| Committed table | V | Fixed-reader top language | Margin |
|---|---:|---:|---:|
| results/t1093/replay/gc/t402.md | 0.779 | 0.579 | 0.200 |
| results/t1212/replay/all/t402/t402.md | 0.766 | 0.579 | 0.187 |
| results/t1224/replay/full/all/t402/t402.md | 0.753 | 0.579 | 0.174 |
| results/t1224/replay/shared/all/t402/t402.md | 0.777 | 0.579 | 0.198 |
| results/t1575/fg/t402.md | 0.769 | 0.579 | 0.190 |
| results/t402/t402.md | 0.777 | 0.579 | 0.198 |
| results/t646/gc/t402.md | 0.779 | 0.579 | 0.200 |
| results/t646/zl/t402.md | 0.777 | 0.579 | 0.198 |
| results/t734/all/t402/t402.md | 0.766 | 0.579 | 0.187 |
| results/t757/full/all/t402/t402.md | 0.753 | 0.579 | 0.174 |
| results/t757/shared/all/t402/t402.md | 0.777 | 0.579 | 0.198 |
| results/t811/cd/t402.md | 0.790 | 0.579 | 0.211 |
| results/t811/fg/t402.md | 0.769 | 0.579 | 0.190 |
| results/t821/t646/it2a/t402.md | 0.775 | 0.579 | 0.196 |
| results/t821/t646/zl/t402.md | 0.777 | 0.579 | 0.198 |
| results/t981/replay/t402.md | 0.777 | 0.579 | 0.198 |
