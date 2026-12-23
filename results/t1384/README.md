# T1384 · Word drift within and across quires

**Supported.** The independent recount reproduces T269 and F271.
In B, the average distance rises within quires and is higher still
across a quire break at the same short lag. A has no verdict because
its published control failed. No comparison failed.

| Layout | Within-quire G | 95% page interval | Cross minus same at 1 | At 2 | Call |
|---|---:|---:|---:|---:|---|
| A | +0.14 | +0.04 to +0.24 | +0.50 | +0.45 | No verdict |
| B | +0.13 | +0.06 to +0.19 | +0.22 | +0.11 | Smooth |

G is the difference between same-quire distances at offsets eight and
one. B clears the .10 bar and its interval excludes zero. “Smooth” is
the study's endpoint rule. It does not establish that every quire
follows the same trajectory or that the current binding is the order
of writing. The extra step in F271 describes the cross-quire contrasts.
The formal “steps” category requires a nearly flat within-quire profile.

[Per-value checks](checks.csv) · [Unrounded distances](keep/means.csv) ·
[Bootstrap estimates](keep/summary.csv) · [Frozen plan](plan.md)

## Block-pair counts and distances

| Layout | Page offset | Same pairs | Same D | Cross pairs | Cross D |
|---|---:|---:|---:|---:|---:|
| A | 1 | 1002 | 1.45 | 148 | 1.95 |
| A | 2 | 683 | 1.53 | 293 | 1.98 |
| A | 4 | 566 | 1.60 | 442 | 1.78 |
| A | 8 | 264 | 1.59 | 679 | 1.61 |
| B | 1 | 7656 | 1.39 | 258 | 1.62 |
| B | 2 | 7072 | 1.49 | 546 | 1.60 |
| B | 4 | 6080 | 1.52 | 1122 | 1.71 |
| B | 8 | 4810 | 1.52 | 1813 | 1.80 |

Each block contains 24 words. Counts refer to pairs of blocks. For
example, the adjacent cross-quire result in B uses eight page pairs.
See [page contributions](keep/pairs.csv) and [quire sizes](keep/quires.csv).

## Independence and loader choice

I wrote neither T269 nor T268. I had seen the shared paragraph loader
in earlier work. The [blind pass](blind/summary.csv) used only the
named texts and ZL3b. I pushed the plan at `aeee1120`, committed toys
at `f8075b52` and committed the blind inventory at `8290b2ed` before
opening the original code. No original code was imported or executed.
The permitted reports gave no operational definition of R. The blind
pass identified all reported quire and pair counts and left distances,
intervals and calls unresolved. Only the reviewed pass decides them.

**Keeping the letters inside braces reproduces the published values.**
Removing them adds a complete block on f58v and another on f43v.
The last column in checks.csv gives the deletion reading beside each
deciding value. Both readings give the same calls.

| Layout | Braced letters | Pages | Words | Blocks | G | Adjacent cross pairs | Adjacent gap |
|---|---|---:|---:|---:|---:|---:|---:|
| A | Keep | 114 | 9304 | 337 | +.1380 | 148 | +.4967 |
| A | Delete | 114 | 9320 | 338 | +.1327 | 151 | +.4906 |
| B | Keep | 82 | 18238 | 722 | +.1286 | 258 | +.2216 |
| B | Delete | 82 | 18263 | 723 | +.1287 | 258 | +.2437 |

## Unstated steps

The [complete table](unstated.csv) gives source lines and effects.
References use base `4a6978b5491d28f8187e683bbd8e665326a5d9ce`.

| Step | Reviewed convention | Effect |
|---|---|---|
| Order | Keep panel identifiers in transcription order within A and B. Use the header Q for quire membership. | Sorting suffixes changes the adjacent B cross count from 258 to 263. |
| Lines | Start at page change or an explicit start. Drop each paragraph's first readable line. Commas and `<->` split tokens. Strip `<~>` without a break. | Only f34r changes from the blind stream. Six joins leave the block count unchanged. |
| Blocks | Filter short pages before indexing offsets, then use complete disjoint blocks per page. | Every page qualifies. Incomplete tails still enter feature selection and scaling. |
| Measurement | Fit the feature panel within each layout. Pool the two distance components separately. | For adjacent A pages in one quire, averaging block ratios would print 1.46 instead of 1.45. |
| Resampling | Resample earlier page indices. Reuse each sample at both offsets. | Pairs retain their offsets and quire class. The later endpoint receives no second weight. |
| Bounds | Restart seed 12 per layout. Index the sorted draws from zero at 7 and 292. | All 300 draws survive and both bounds in each layout agree at printed precision. |

The [feature table](keep/features.csv) lists population means and variances.
Within each layout, select the most frequent units in each family, breaking
ties by first appearance.

| Feature | Number |
|---|---:|
| Within-word glyph fraction | 14 |
| First and last glyph indicators | 8 and 6 |
| First and last two-glyph indicators | 8 and 8 |
| Whole-word indicators | 10 |
| Word length in glyphs | 1 |

The recount standardizes each coordinate using the layout population
variance. For two blocks let O be the squared Euclidean distance between
their mean vectors and let V1 and V2 be their sums of within-block
population variances. The expected component is
`E = (2 V1 + 2 V2 + O) / 47`. This decomposes T268's pooled variance
into within-block and between-block terms. For a given group and offset,
`D = sum(O) / sum(E)`. Each earlier page stores these sums for all
its outgoing block pairs. Recompute both ratios and G on every draw.
The [draws](keep/bootstrap.csv) give both distances and their difference.

## Text and precision audit

No numerical transcription errors found. The following details explain
apparent discrepancies.

| File and line | Reading |
|---|---|
| `tasks.csv:269–270`, `scripts/t268_crosspage.py:37–42`, `scripts/t269_quire.py:54–63` | The parent's “mean R” is shorthand. R returns two components and the implementation divides their sums. |
| `results/t269.md:16,21`, `results/t269_B.md:5,10` | B's adjacent difference is 1.615165766 minus 1.393538397, or +.221627369 before display rounding. The printed +.22 is correct. |
| `results/t269.md:9–10`, `results/t269_A.md:9–10`, `findings.csv:272` | A's SLOW result prints +.10. F271 records it just below the cutoff. The printed failure stands. Controls were taken as given. |
| `findings.csv:272`, `scripts/t269_quire.py:100–104` | “Add a step” describes B's boundary gap. The mutually exclusive formal class remains smooth. |

## Validation

| Checks | Passed | Failed |
|---|---:|---:|
| Deciding T269 and F271 fields, including repeats | 147 | 0 |
| Parent adjacency diagnostics | 14 | 0 |
| Fixture and mutation pairs | 3 | 0 |
| Generated CSVs identical across complete reruns | 21 | 0 |

Counts and labels require equality. Distances and contrasts must round
to the printed hundredth. For each endpoint, estimate the simulation
error from 10000 draws of its empirical order statistic using seed 1384.
Both runs use the same bootstrap size, so target SE equals recount SE.
The tolerance is .005 plus four times the root sum of squared SEs.
It applies only to the comparison, never to the decision rule.

| Bound | Recount | Each SE | Tolerance |
|---|---:|---:|---:|
| A lower | .044456 | .003955 | .027374 |
| A upper | .240414 | .006720 | .043011 |
| B lower | .057764 | .007904 | .049713 |
| B upper | .189772 | .005849 | .038090 |

## Reproduction

The only transcription is `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`
([digest](blind/input.csv)). Use a 3.10 interpreter with only the standard
library. Set `PY` to its path and run serially from the worktree root.
The final comparison reads the reports and findings from this checkout.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
for file in scripts/t1384_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for pass in one two
do
    out=results/t1384/$pass
    nice -n 10 "$PY" -I -S -B scripts/t1384_blind.py "$data" "$out/blind"
    nice -n 10 "$PY" -I -S -B scripts/t1384_review.py "$data" "$out"
    nice -n 10 "$PY" -I -S -B scripts/t1384_checks.py "$data" "$out"
    for group in blind keep discard
    do
        diff -r "results/t1384/$group" "$out/$group"
    done
    cmp results/t1384/checks.csv "$out/checks.csv"
done
```

The manual source audit is in unstated.csv. No recreation, German
or habit control was run.
