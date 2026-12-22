# T731 · Longer paragraph-final words on lines with uncertain spaces

**Mixed** under the [exploratory rule](plan.md). In ZL section B,
the marked-minus-unmarked difference remains positive after matching
on page and nearest word count. It also remains positive when only
exact word counts are used. In the main comparison even lines with
marks solely away from the last word show a positive difference.
This fails the rule for a link confined to the last gap.

| B group | ZL lines | ZL difference (95% interval) | GC lines | GC difference (95% interval) |
|---|---:|---|---:|---|
| All matched | 188 | +.460 [.151, .744] | 214 | +.365 [.095, .628] |
| Exact counts only | 47 | +.437 [.106, .815] | 53 | +.710 [.368, 1.110] |
| Adjacent | 56 | +.713 [.228, 1.245] | 65 | −.164 [−.532, .214] |
| Elsewhere only | 132 | +.353 [.047, .611] | 149 | +.595 [.317, .868] |

[Every estimate and match count](tables.md) · [Controls](control.md) · [Unmatched comparison](../t727/tables.md)

![Paragraph-final length differences by location of uncertainty and by reading](t731.svg)

## How to read the comparison

Keep T727's original word boundaries and lines outside the unanimous
T723 sample. D subtracts the mean length of the other readable words
from the last word's length and divides by the reading's full section
SD on continuing lines. A comma anywhere on the line in any reading
makes a line marked. A comma immediately before any reader's own final
token puts it in the adjacent group, even with marks elsewhere too.

The two readers can disagree on the final word and on eligibility.
The adjacent estimate changes sign between readings, with GC's interval
spanning zero. This comparison uses each reading's own eligible lines
and matches. It does not estimate a paired reader difference. The
[own-adjacent column](tables.md#matching-inventory) counts all marked
lines where the analyzed reader marked that last gap before matching.

For each marked line, use every unmarked paragraph-final line with
the same readable word count on that page. If none match exactly, take
all lines at the nearest count. Average tied controls. A control may
serve several marked lines. Each matched marked line has the same weight.
Report 95% percentile intervals from 2,000 resamples of whole matched
pages with replacement, Random(731). All matches from a sampled page
move together. This preserves control reuse.

| Reading | Marked | Exact | Nearest fallback | No page match | Distinct controls | Maximum count gap |
|---|---:|---:|---:|---:|---:|---:|
| ZL B | 245 | 47 | 141 | 57 | 55 | 8 |
| GC B | 267 | 53 | 161 | 53 | 65 | 10 |
| ZL A | 77 | 3 | 16 | 58 | 15 | 6 |
| GC A | 78 | 4 | 15 | 59 | 14 | 6 |

Exact matches are a minority. The exact-only ZL B interval for marks
elsewhere includes zero [−.034, .790]. The registered nearest comparison
decides. Only 19 marked lines in each A reading have matches. Both
overall A intervals span zero. The rule's label “line-length artifact”
in those descriptive rows cannot establish a cause. An exact adjacent
row in A uses one page, so its bootstrap has no variation.

## Verification

T723 and T727 tables reproduced byte for byte before new measurements.
Planted shifts, multiple exact matches, tied distances, reuse, page
exclusion and decision precedence passed. A separate enumeration of all
same-page distances verified each donor set. Group counts and weighted
means reconstruct the pooled comparisons. A fresh run reproduced the
tables. Each deliberate error below stopped at the expected check.

From the worktree root with NumPy and T727's cached inputs run

```sh
run_match() {
    nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t731_match.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_match control | diff -u results/t731/control.md -
run_match score | diff -u results/t731/tables.md -
nice -n 10 python3 -I -B scripts/t731_graph.py
```

| Option to `run_match control` | Check |
|---|---|
| `--mutate=comma` | Adjacent flag |
| `--mutate=tie` | Missing tied donor |
| `--mutate=edge` | Decision at zero |
| `--mutate=prior` | Earlier tables |
