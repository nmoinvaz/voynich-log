# T1026 · Independent recount of T853

Issue 629. Inputs read before any count: results/t853/README.md, results/t853/plan.md and the rule
on issue 456. T853 code and its tables (slots, hits, draws) are not read until the blind pass is
committed. Python standard library only, one process, below-normal priority.

## What is rebuilt

Readings: ZL3b-n.txt and IT2a-n.txt from dl/ivtff, each apart. Per reading, A and B pooled, A and B
beside, using one page map: the `$L=` value of the page header in ZL3b, applied to both readings by
page name.

Blind-pass parse conventions (written before counting; the plan leaves them unstated):

| Step | Blind convention |
|---|---|
| Native P line | locus type starting with `P` in file order within a page |
| Paragraph | explicit: from a line holding `<%>` through the line holding `<$>`; a P line outside both is in no paragraph |
| Line text | strip `<!...>` comments and `<%>`, `<$>`; `[a:b]` takes `a`; `{xy}` keeps `xy` when a-z, else the line is unreadable |
| Word split | `.`, `,` and whitespace split words; empty words dropped |
| Unreadable line | any remaining character outside a-z, or a `<->` or `<~>` marker; no pair uses it and no pair bridges it |
| Glyphs | `ckh`, `cth`, `cph`, `cfh`, `ch`, `sh` are one glyph each (bench tried first), every other letter is one glyph |
| Offsets | one per glyph, one per space, from zero; line width is glyphs plus spaces |
| Eligible slot | pair (upper, lower) of consecutive native lines in one paragraph, both readable; offset o interior (not first or last glyph) of a word that is neither first nor last on that line, on both lines |
| Gallows | k, t, p, f, ckh, cth, cph, cfh |
| Stratum | page, lower fifth `floor(5*o/width_lower)`, parity of lower line's zero-based ordinal among all native P lines on the page |

## Statistic

Hit: slot with a gallows on both lines. Expected: sum over strata of u*l/n (u upper gallows, l lower
gallows, n slots). Report observed, expected, ratio, for pooled, A and B.

## p

Under exchange of lower flags within strata the pooled count is a sum of independent
hypergeometrics. Compute the exact upper tail P(X >= observed) by integer convolution of the
stratum pmfs (no sampling). Compare with T853's sampled p (9,999 draws, plus one) by the
Monte Carlo standard error sqrt(p(1-p)/10000); a sampled p within 3 standard errors of the exact
tail counts as reproduced. Also draw 9,999 exchanges with Python's `random` (fixed seed) as a
cross-check; its draw stream differs from numpy PCG64, so only the exact tail judges.

## Checks (checks.csv, one row each; failing cases as file:line)

1. Eligible offsets per reading equal 18,911 (IT2a) and 16,856 (ZL3b); also A and B subtotals
   against T853's README table (IT2a A 3,266, B 15,645; ZL3b A 2,977, B 13,879).
2. Paired gallows equal 642 (IT2a), 584 (ZL3b); A: 89, 94; B: 553, 490.
3. Expectations equal 629.75 (IT2a), 557.54 (ZL3b), A 88.78, 78.81, B 540.97, 478.73, to 1 decimal.
4. Ratios and p within the rule above; verdict `refuted at gated strength` (p > .05 in both) holds.
5. No line is both upper and lower within a stratum.
6. Toy: exhaustive enumeration of lower flag permutations in a small stratum matches u*l/n.
7. Negative control: one-space mutation of a lower line (an inserted space) changes the hit count
   or slot count.

## Verdict rule (from the issue)

supported if offsets and pairs reproduce exactly and expectations to 1 decimal; refuted if one fails
under that reading, with a concrete case; undecided if a check cannot run. After the blind pass the
reviewed code is read and any convention taken from it goes in the README unstated-steps table with
its measured effect. This file is frozen once pushed.

## Files

scripts/t1026_recount.py, results/t1026/{plan.md,checks.csv,unstated.csv,README.md}.
