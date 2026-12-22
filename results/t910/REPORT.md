# T910: is a paragraph a vocabulary unit within its page?

Rule and gate: `plan.md` (frozen, amended once under Deviations before any gate row was read). Script: `scripts/t910_par.py`.

## Verdict

| Language | Verdict |
|---|---|
| A | untestable (both cells fail the plant detection bar) |
| B | undecided: ZL3b refuted, IT2a supported |

## Cells

| Cell | Plant detected | False positives | Plant excess | Real excess | 95% upper | p | Call |
|---|---:|---:|---:|---:|---:|---:|---|
| ZL3b A | 75.5% | 0.5% | 5.58% | 2.29% | 5.14% | .105 | untestable |
| IT2a A | 71.5% | 2.0% | 5.31% | 2.56% | 5.44% | .082 | untestable |
| ZL3b B | 99.5% | 0.0% | 8.03% | 3.76% | 6.56% | .016 | refuted |
| IT2a B | 99.5% | 0.5% | 7.89% | 4.60% | 7.32% | .004 | supported |

![excess by cell](t910.svg)

ZL3b B misses the .0125 bar by .004 and its upper bound (6.56%) sits under the plant's 8.03%, so the rule calls it
refuted. IT2a B passes at p = .004. The two B readings disagree, so the language is undecided.

## Beside the verdict

- Exchange null (words exchanged among a page's paragraphs), no verdict: C is above it in every cell, D 2.4, 2.9,
  8.2, 9.0 (ZL A, IT A, ZL B, IT B). The paragraphs differ from their page. Most of that is smooth drift, which
  the rotation null already holds.
- Timm placebo: 1, 5, 7 and 7 of 20 texts have p < .0125 (ZL A, IT A, ZL B, IT B). None reaches the 10 of 20 bar, so
  the call is not explained-by-control. The texts' mean excess in B is 4.2% (ZL layout) and 4.7% (IT layout), the same as
  the real 3.8% and 4.6%. At .0125 about 0.25 of 20 texts should pass. The statistic is not specific to paragraphs
  in a text with self-citation.
- A likely cause, not tested: a rotation puts the page's seam (its last words beside its first) inside a paragraph,
  while the real cut puts it at a paragraph edge. That lowers the null under any drift. The gate's false-positive
  worlds are themselves rotations and cannot show it.

## Reproduction

Score, placebo (all four cells) and the IT2a A gate rerun byte-identical with and without `-I`. The other three gates
were not rerun. Gate about 1.5 h in one process, placebo 2 min with 4 workers, score 50 s.
