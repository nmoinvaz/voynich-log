# T977: is a Currier B paragraph a vocabulary unit once the page seam stays out of it?

Rule and gate: `plan.md` (frozen before any manuscript C). Script: `scripts/t977_par.py`.

## Verdict

B: refuted. Both readings are refuted, so the pair is refuted.

## Cells

| Reading | Plant detected | False positives | Plant excess | Real excess | 95% upper | p | Call |
|---|---:|---:|---:|---:|---:|---:|---|
| ZL3b B | 97.5% | 0.0% | 5.82% | 0.87% | 3.03% | .246 | refuted |
| IT2a B | 97.0% | 0.0% | 5.70% | 1.71% | 3.88% | .118 | refuted |

![excess by reading](t977.svg)

Neither reading clears p < .0125, and each upper bound sits well under the plant. A paragraph effect the size of
the .4 homing plant is excluded. One a third its size is not: the IT2a upper bound is 3.88%.

## Checks, committed before any manuscript C

| Check | ZL3b layout | IT2a layout | Bar |
|---|---:|---:|---|
| Timm texts at p < .0125 | 0 of 20 | 0 of 20 | under 3 |
| Timm mean D | 0.10 | 0.33 | at most 1 |
| Latin running text at p < .0125 | 1 of 20 | 0 of 20 | at most 3 |
| Latin, new chapter per paragraph | 20 of 20 | 19 of 20 | at least 16 |

The statistic sees a topic change when there is one, and reads null on texts with drift but no boundary. T910's Timm
texts gave a median D near 2 under the rotation null.

## Against T910

| Null | ZL3b B excess | IT2a B excess |
|---|---:|---:|
| T910, page rotated (seam inside a paragraph) | 3.76% | 4.60% |
| T977, paragraph sizes permuted (seam at the edge) | 0.87% | 1.71% |

Most of T910's excess came from the seam.

## Beside the verdict

Exchange null (words exchanged among a page's paragraphs), no verdict: D 8.6 (ZL3b) and 8.8 (IT2a), excess about
12% and 13%. Paragraphs differ from their page's mix of words, as F191 and F653 say. Smooth drift along the page
accounts for nearly all of it, and the permuted cuts keep that drift.

## Reproduction

Score, the Timm and Bible checks, and the IT2a gate rerun byte-identical with and without `-I`. The ZL3b gate was
not rerun. Checks 5 min with 4 workers, each gate about 42 min in one process, score 40 s.
