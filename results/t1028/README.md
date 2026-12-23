# T1028: independent recount of T875

**Supported** under the rule fixed in plan.md: paragraph, page and head counts reproduce exactly, and
T over its shuffle mean is 1.02 in ZL3b and 1.01 in IT2a. **The IT2a second decimal is not stable.**
It sits on the 1.005 rounding boundary, so it depends on the seed. T875's refutation is unaffected:
p is .41 to .46 in every seed here.

## Checks

| Check | ZL3b published | ZL3b recount | IT2a published | IT2a recount |
|---|---:|---:|---:|---:|
| eligible paragraphs | 400 | 400 | 405 | 405 |
| pages | 68 | 68 | 69 | 69 |
| heads p / t / k / f | 250/103/32/15 | 250/103/32/15 | 251/110/30/14 (gate.json) | 251/110/30/14 |
| features | 33 | 33 | 33 | 33 |
| T (score.json) | 3375.706175 | 3375.706175 | 3363.630955 | 3363.630955 |
| T / shuffle mean, judged seed | 1.02 (1.0201) | 1.02 (1.0240) | 1.01 (1.0091) | 1.01 (1.0071) |
| p, no verdict | .42 | .42 | .44 | .45 |

T has no random part and matches to all printed digits, so the parse, features and residuals are the
same. Only the shuffle draws differ. checks.csv has no failing row.

## How stable the ratio is

| Estimate of T / shuffle mean | ZL3b | IT2a |
|---|---:|---:|
| judged seed, 9,999 draws | 1.0240 | 1.0071 |
| 20 further seeds, lowest | 1.0198 | 1.0026 |
| 20 further seeds, highest | 1.0273 | 1.0069 |
| seeds of those 20 giving the published 2 decimals | 15 | 9 |
| pooled, 209,979 draws (seeds.csv) | 1.0239 | 1.0047 |
| pooled, another 100,000 draws (sdcheck.csv) | 1.0253 | 1.0052 |
| both pooled, weighted by draws | 1.0244 | 1.0049 |

- One 9,999-draw run has a standard error of about .0022 on the ratio.
- IT2a: the pooled estimates fall on either side of 1.005. Weighted together they give 1.0049,
  within one standard error (.0004) of the boundary. These draws cannot say whether the figure is
  1.00 or 1.01. Both the judged seed and T875's seed landed high.
- ZL3b: the pooled estimates also straddle 1.025. Weighted together they give 1.0244, about 1.5
  standard errors below it, so 1.02 is likely but not certain.
- The 20 seeds spread less than the standard error predicts. A side check over 200 seeds of 500
  draws matched it (.0099 against .0100 in ZL3b, .0099 against .0099 in IT2a), so that was chance.
  This check was added after the plan.

## Unstated steps

"Plan text" says whether T875's prose fixes the step. The plan also names `scripts/t806_tie.py` as
the parser, which fixes the text cleaning by reference. The reviewed reading is used above. Each row
changes one step, with the judged seed. A bold ratio misses the published 2 decimals.

| Step | Plan text | Reviewed reading | Alternative | ZL3b paragraphs | ZL3b ratio | IT2a paragraphs | IT2a ratio |
|---|---|---|---|---:|---:|---:|---:|
| comma | silent | word space | join | 400 | **1.00** | 405 | 1.01 |
| apostrophe | silent | dropped | own glyph | 400 | **1.03** | 405 | 1.01 |
| `[a:b]` | silent | first reading | word unreadable | 400 | 1.02 | 405 | 1.01 |
| `{..}` ligature | silent | letters kept | word unreadable | 400 | **1.03** | 405 | 1.01 |
| `@NNN;` | silent | one glyph | dropped | 400 | **1.03** | 405 | 1.01 |
| `@NNN;` | silent | one glyph | word unreadable | 400 | 1.02 | 405 | 1.01 |
| ch, sh | stated | one glyph each | two letters | 400 | **1.05** | 405 | **0.99** |
| head gallows | stated | plain or benched | plain only | **399** | **1.03** | **402** | **1.04** |
| first paragraph | partly | first on the page | first eligible | 400 | **1.05** | 405 | **1.10** |
| first paragraph | stated as covariate | covariate | left out | 400 | **0.90** | 405 | **0.88** |
| page mean | silent | eligible bodies | all B bodies on the page | 400 | **1.01** | 405 | **0.95** |
| sd of residual | silent | word-weighted | unweighted | 400 | **1.04** | 405 | **1.04** |
| P loci | partly | every P type | P0, P1, Pb only | **388** | **1.10** | **404** | 1.01 |
| word empty after cleaning | silent | kept as `?` | skipped | 400 | 1.02 | 405 | 1.01 |

- IT2a has none of the marks in the first six rows, so those alternatives leave it unchanged.
- The page mean, the sd weighting and the first paragraph are unstated in the prose and move the ratio
  past 2 decimals. T875's plan does not fix its statistic to that precision without the code.
- unstated.csv adds pages, head counts, T and the first changed paragraph as file:line. Its
  `paragraphs_changed` counts paragraphs whose head or body word count differs, not glyph changes.

## How independent

- plan.md (fd3b907a) and a blind pass (c4495140) were pushed before any T875 or t806 script or JSON
  output was opened. The blind pass already gave every count and both 2-decimal ratios.
- Not blind to the targets: the named sources publish them.
- Not naive on the parser: handover notes from earlier recounts already described t806's handling of
  gaps, `@NNN;`, `[a:b]`, dots and commas. T903's summary, seen before the plan, names apostrophes and
  commas as moving T875.
- After the blind pass, one convention was adopted (the last table row). It changed no number.
- The negative control (plain heads only) fails the checks in both readings.

## What ran

Python 3.10.0 standard library, `python -I -B`, one process, below-normal priority. All exit 0.

| Script | Output | Two runs byte-identical |
|---|---|---|
| `scripts/t1028_recount.py` | recount.csv, paragraphs.csv | yes |
| `scripts/t1028_compare.py` | checks.csv, unstated.csv, seeds.csv | yes |
| `scripts/t1028_sdcheck.py` | sdcheck.csv | yes |

`blind/` holds the first pass. `--set empty_word=skip` reproduces it. Plants, gate and placebo were not
recounted. No decoding was attempted.
