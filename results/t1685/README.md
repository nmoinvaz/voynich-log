# T1685: does an independent recount reproduce T1630's page-end squeeze test?

**Verdict: refuted, on one count.** Every deciding value that decides the squeeze call reproduces: 23 pages, 794 full lines, D = -3.7175, p_hi 1.0000, first-3 +2.35, both control gates, and the call (refuted). One deciding value does not: T1630's README says 19 of the 23 pages have D < 0; the recount gives 20 (`results/t1630/README.md:17`). The per-page D values are consistent with the matching mean, so the 19 does not follow from T1630's stated rule. The failing row is a supporting count, not a verdict-bearing statistic. The call "no page-end squeeze" stands.

Rules and tolerances: `plan.md` (sha256 29fdbb14d76dba9019cbcd0c6556ae1e14716d1296fb4bcbedc85b43ce1330db), written before any count and not changed. No T1630 script was supplied in the worktree (only `results/t1630/README.md` and `plan.md`), so none was opened. Draw counts are the plan's: 10,000 shuffles, 20 control draws.

## Deciding rows (`blind.csv`, written before any search for T1630 code)

| row | T1630 | recount | tolerance | result |
| --- | --- | --- | --- | --- |
| eligible pages ($L=B, $I=S, >= 6 full lines) | 23 | 23 | exact | pass |
| full lines | 794 | 794 | exact | pass |
| D, last 3 glyphs | -3.7175 | -3.7175 | exact | pass |
| p_hi (10,000 shuffles) | 1.0000 | 1.0000 (10,000 of 10,000 hits) | pooled SE, 0.0004 | pass |
| pages with D < 0 | 19 | **20** | exact | **FAIL** |
| first 3 minus rest | +2.35 | +2.35 | exact | pass |
| first 3 p_hi | .0001 | 0.0001 (0 hits) | pooled SE, 0.0004 | pass |
| control planted p < .01 | 20 of 20 | 20 of 20 | 4 SE pooled, 0.218 | pass |
| control unplanted p < .01 | 0 of 20 | 0 of 20 | 4 SE pooled, 0.218 | pass |
| control gate (>= 18, <= 1) | pass | pass | gate | pass |
| call | refuted (D <= 0) | refuted | rule | pass |

Failing case: the three pages with D > 0 are f108v (+5.09), f112r (+4.38) and f112v (+1.17) (`pages_it2a_recipe.tsv`, from IT2a-n.txt lines of those pages). T1630's 19 implies four. D by glyph units gives 20 negative pages too; by words, 16. No variant tried gives 19. T1630's `pages.tsv` was not supplied, so the fourth page cannot be located.

Exact null (not draw-based): the null mean of D is 0; the null variance per page is n^2 s^2 / (3 (n-3)(n-1)). For the 23 pages the null sd is 0.5395 glyphs, so D is 6.89 sd below the null mean. The shuffle p_hi of 1.0000 and the lower-tail floor 0.0001 are what that z gives.

Control: planted D ranges 3.67 to 5.87, planted p is the floor 0.0001 in all 20 draws. Unplanted D ranges -1.00 to +1.08, p from 0.021 to 0.961, none below .01 (`control.tsv`). With these counts the gate is far from its bars, so the choice of random stream cannot flip it.

## Beside the verdict (not deciding)

| row | T1630 | recount | result |
| --- | --- | --- | --- |
| IT2a recipe last 3 glyph units, words | -2.75, -0.42 | -2.75, -0.42 | pass |
| IT2a recipe first 3 words, p_hi | +0.34, .013 | +0.34, 0.013 (tol 0.0069) | pass |
| null sd glyphs, words | 0.54, 0.15 | 0.54, 0.16 (exact 0.1567) | words FAIL (README.md:22 says "about") |
| IT2a other: pages, last g, first g, last u, last w, first w | 102, -4.37, +4.59, -3.67, -0.62, +0.75 | same | pass |
| ZL3b recipe (exploratory): pages and 5 means | 23, -3.66, +2.34, -2.70, -0.34, +0.20 | same | pass |
| ZL3b other (exploratory): pages, last g, first g, last w, first w | 106, -3.93, +4.39, -0.61, +0.69 | same | pass |
| ZL3b other last glyph units | -3.27 | -3.29 | FAIL (README.md:28), unexplained |
| CREMMA Latin (exploratory): pages, last 3 g, first 3 g, last 3 w | 115, +1.25, -0.25, +0.40 | same | pass |
| CREMMA folders | 21 | 21 in the data, 20 hold an eligible page | wording (README.md:36) |
| CREMMA per-manuscript last 3 range | -2.6 to +6.2 | -2.59 (LaurentianusPluteus33.31) to +6.22 (Mazarine915) | pass |

Not checked: the post-verdict profile (`profile_exploratory.tsv` bins are not defined well enough to rebuild), `calib_cremma.tsv` per-manuscript page counts.

On the ZL3b glyph-unit gap (exploratory, `scripts/t1685_zlunits.py`): keeping braces in the text, keeping apostrophes, parsing units across word breaks and dropping commas all give the same -3.29. Glyph counts and words for the same pages match, so the difference sits in the unit parse only. Open.

## Loader era

IT2a holds no braces, apostrophes or commas, so one loader reproduces everything and there is no old-loader versus committed-loader difference for the deciding set. For ZL3b the glyph means match with `{...}` letters kept, so the logged values do not need the old loader that deleted them.

## Unstated steps (taken from the most direct reading; T1630's code was not supplied)

| step | choice | effect |
| --- | --- | --- |
| page and locus parse | header `<fNN> <! ...>` fields by `$X=`; locus type letter P; any flag character | none; counts match |
| gap and last-line tests | on the raw text before markup deletion | none |
| "10 paragraph lines" for the other set | counts every P line, last and gap lines included | 102 and 106 pages match |
| ZL3b sets | its own `$L` and `$I` | 23 and 106 match |
| ZL3b `[a:b]` | regex first (handles `[{cto}:@194;]`), then `<...>`, then braces and apostrophes drop out | matches |
| null shuffle | one in-place `random.shuffle` of line indices per page per shuffle, cumulative; first and last from the same shuffle; glyphs, units and words share the shuffle | draw-based values only |
| control permute | `random.shuffle` of each page's line texts, pages in order, one stream per draw | draw-based |
| plant | k = max(1, round(0.08 g)) with Python round (half to even); each of k repeats picks a word uniformly, then a glyph position uniformly in it, on the updated word | planted score only |
| control seeds | the plan's strings and 1630 + 1000 (d + 1); same seed for both copies | draw-based |
| "D < 0" count | strict, from per-page glyph D | the failing row |
| CREMMA string join | `String` contents joined by a space; page = file; lines counted in `MainZone` blocks only | matches |
| rounding | Python `%.nf` on the float | none seen; no tie check run |

Plan defects found: README.md:17 gives a count not derivable from the stated rule; README.md:22 "about 0.15" for a word null sd of 0.157; README.md:36 "21 manuscript folders" counts folders in the data, not folders holding an eligible page.

## Reproducibility

`PYTHONHASHSEED` 0, 1, 2, 3, 4 and a default run (`run2`): every output file is byte-identical to this folder's (`cmp`). Nothing depends on hash order. Each run, one process under `nice -n 10`: count 30 s, control about 150 s, CREMMA 27 s.

| command (from the worktree root, DL = the data folder) | stage |
| --- | --- |
| `python3 -I -B scripts/t1685_recount.py DL results/t1685 count` | eligible, scores, exact null |
| `... control` | planted and unplanted control, 20 draws |
| `python3 -I -B scripts/t1685_cremma.py dl/t1685_cremma/repo/data results/t1685` | CREMMA calibration |
| `... blind`, `... checks` | `blind.csv` (deciding), `checks.csv` (all) |

## Files

`plan.md`, `README.md`, `blind.csv`, `checks.csv`, `eligible.csv`, `scores.tsv`, `pages_it2a_recipe.tsv`, `lines_it2a_recipe.tsv`, `control.tsv`, `control.txt`, `cremma.tsv`, `sources.md`; scripts `scripts/t1685_recount.py`, `scripts/t1685_cremma.py`, `scripts/t1685_zlunits.py`.
