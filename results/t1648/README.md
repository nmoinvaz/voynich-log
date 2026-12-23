# T1648 · Independent recount of paragraph position

**Supported.** T1642's pooled result reproduces under its amended
rule. Neither control misses its bar. No comparison failed. A larger
fraction of first forms occurs later in the paragraph at fixed line
position in GC2a. The three families differ in direction. The result
cannot distinguish a gradual trend from a change after the first line.

| Reading and subset | Pooled c | 95% interval | Pooled r | 95% interval |
|---|---:|---|---:|---|
| GC2a all | .0697 | .0407 to .1001 | .1514 | .1184 to .1822 |
| GC2a later lines | .0426 | .0044 to .0817 | .1617 | .1288 to .1925 |
| IT2a all | .0641 | .0342 to .0952 | .1519 | .1197 to .1816 |
| IT2a later lines | .0260 | −.0137 to .0641 | .1596 | .1245 to .1909 |

| GC2a | ch/sh | o/qo | t/k |
|---|---:|---:|---:|
| Twins | 19 | 23 | 25 |
| All lines, c | .237 | .070 | −.106 |
| Later lines, c | .087 | .054 | −.015 |

| Control | Required | Original | Blind | Reviewed |
|---|---:|---:|---:|---:|
| c plant, exclude zero | 18/20 | 20 | 20 | 20 |
| r plant, include zero | 18/20 | 19 | 18 | 19 |

The deciding sample has a positive lower endpoint. The r-only control
changes by one copy between passes. It passed in both. IT2a is
exploratory. Its later-line interval includes zero. No word meaning
or cause follows from these measurements.

## Independence and data

I wrote neither T1642 nor T1624. I had no recollection of T1642 code.
The worktree began at d78496e1. Before the blind pass I used #1251,
the permitted task rows, T1642's report and amended plan at 0596e5ed,
and T1607's plan at 14af6c4c. I pushed the plan at d3fe741e before
counting. With the coordinator's approval I read only the GC mapping
as data after that push. Its digest matches T1607's plan. Both
transcription digests also match. I pushed the blind lists at
1ce3a187, controls at 732fc148 and fits at 3bbaf6df before opening
the original code. I never imported or ran it.

| Input | SHA-256 |
|---|---|
| DATA/ivtff/GC2a-n.txt | b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f |
| DATA/ivtff/IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |
| results/t442/t442b_tables.json | 688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f |

| Pass | Paragraphs | P lines used | Mid-line tokens | Twin rows |
|---|---:|---:|---:|---:|
| GC2a blind | 685 | 3956 | 26222 | 14140 |
| GC2a reviewed | 685 | 3956 | 25924 | 14001 |
| IT2a both | 666 | 3934 | 24641 | 13389 |

The GC rendering and exclusion conventions account for the difference.
For example, the native exclamation mark in GC2a f1r.1 renders as sh.
The reviewed rule excludes its word from line ranks while retaining
its rendered length in paragraph position. The committed reader suffices.
Both passes keep letters between braces.

## Steps resolved by review

References are relative to scripts/ at 0596e5ed. The same table is
in unstated.csv. Effects of changes that interact are reported jointly.

| Source | Convention | Effect |
|---|---|---|
| t442_ivtff.py:19–43,59–60 and t1642.py:44–49 | Resolve alternatives before removing markup. Process extended codes as single units. Map unknown GC units to ?. Remove apostrophes after rendering. Exclude native ! and ? as well as rendered ?. | GC ! can render as sh. Excluding it and resolving unknowns changes the eligible tokens and line ranks. The tar/kar twin disappears. The IT sample stays fixed. |
| t1600.py:20–22 and t1642.py:34–49 | Allow an omitted locator. Retain brace contents. Count @nnn; as one glyph. Include the rendered lengths of rejected words. | Paragraph counts stay fixed. Extended codes can change the cumulative fraction for other words. |
| t1600.py:63–85 and t1642.py:90–114 | Sort twins within family. Replace each t in turn even inside a composite glyph. Reuse all memberships in subsequent subsets. | Fixes row and random draw order. A token may contribute more than once. |
| t1642.py:218–234 | Shuffle kept interiors even on unscored lines before shuffling lines within each paragraph. | Changes which random draws reach the scored lines. The locator travels with the line. |
| t1642.py:237–262,337–342 | Number copies from zero. Use one uniform draw per row in paragraph order even when the flip is impossible. | The control streams differ from grouping by twin and drawing only for possible flips. The reviewed line-only count gains one across all convention changes. |
| t1642.py:102–114,195–214 | Include empty paragraph blocks. Restart the seed for each fit. Draw paragraph indices one at a time with integer sampling. | Changes interval endpoints compared with bulk sampling. Point estimates for a fixed sample are unchanged. |
| t1642.py:117–143,171–185 | In the alternate fit subtract full-sample twin predictor means once. Within each resample recenter outcomes by twin and adjusted predictors by family. | The alternate point fit agrees with direct twin centering. Its resampled predictor means can differ. The deciding fit is unaffected. |
| t1642.py:381–393 | Filter by language after defining twins. For the later-line fit omit rows while retaining original heights, totals and paragraph blocks. | The smaller sample keeps its original glyph positions. It tests persistence beyond the opening line without resetting the clock. |

## Precision and text notes

The comparison table has one row per check with the original source
line in its name. Estimates match at the printed precision. The
control counts and qualitative calls agree exactly. Fixed settings
record the rules used in each pass. The two requested plants are in
scope. The additional large plant has no value in the target README.

The target uses 1000 paragraph draws per fit and 20 copies per arm
(scripts/t1642.py:21,195–214,337–342). For simulated endpoints, SD
and half-width I estimated sampling error from repeated draws of the
saved slope distribution. The original did not publish its draws.
Both sides therefore use the same estimated error at equal draw
counts, combined as in plan.md. This allowance does not supply
independent evidence. The count allowance uses the pooled boundary
rule. Sampling follows ordered lists. Dictionaries preserve file
order or are indexed by key. No outcome depends on hash iteration.

| Location in results/t1642 | Detail |
|---|---|
| plan.md:47–48,64 | The exclusion tests the native marks as well as rendered uncertainty. The list of glyph units omits single-unit @nnn; codes. |
| plan.md:27–28 | The displayed factors are rounded. Multiplying them gives .052744612. Full normal quantiles and the unrounded forecast give .05274085, reproducing .052741 and the amended .0528. |
| plan.md:71–73 | In the alternative fit, predictor shifts are fixed before the bootstrap. The response mean is recomputed within each twin. |
| README.md:58–59 | The approximate SE .0152 agrees with half-width divided by 1.96 (.01516). The direct SD is .01497. Both pass the registered tolerance. |

The original rule in tasks.csv:1643 predates the amendment. The
amended c plant and equivalence band govern the comparison.

## Reproduction

Use one process. RUN below denotes the 3.14 interpreter with flags
`-I -B` and niceness 10. DATA is the local dl directory. Set OUT to
results/t1648 for the first pass and results/t1648/second for a fresh
repeat. R denotes scripts/t1648_recount.py, C denotes
scripts/t1648_compare.py. Run from the repository root.

| Invocation | Exit |
|---|---:|
| RUN R --verify and RUN C --verify | 0 each |
| RUN R --mutate and RUN C --mutate | 1 each, expected |
| RUN R --verify --review | 0 |
| RUN R DATA OUT/blind counts | 0 |
| RUN R DATA OUT/blind time | 0 |
| RUN R DATA OUT/blind controls | 0 |
| RUN R DATA OUT/blind score | 0 |
| RUN R DATA OUT/review counts --review | 0 |
| RUN R DATA OUT/review time --review | 0 |
| RUN R DATA OUT/review controls --review | 0 |
| RUN R DATA OUT/review score --review | 0 |
| RUN C OUT | 0 |
| Byte comparison for each generated CSV | 0 each |

A timed step builds the first planted copy's paragraph sums and
computes a point fit and one paragraph resample. The blind step took
12.97 ms and the reviewed step 12.04 ms. Timings go to the terminal.
Repeat the counts, controls, scores and comparison table. Compare
the files in both blind/ and review/ and checks.csv byte for byte.
The second pass matched all 13 generated files. Both passes gave
124 checks with zero failures.
