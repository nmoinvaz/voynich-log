# T735 · Doubtful spaces cluster on particular lines

**Line-level by the pooled exploratory rule.** Both readings show more
lines with at least two marks than expected from within-page exchange.
They also flag the same lines more often than their page rates predict.
The excess of repeated marks is modest in ZL. Section B alone has a
ZL interval spanning one.

[Plan](plan.md) · [Complete tables including hands and positions](tables.md) · [Controls](control.txt)

| Sample | Reading | Lines with multiple marks | Exchange mean | Ratio (95% page interval) |
|---|---|---:|---:|---|
| All | ZL | 524 | 497.14 | 1.054 [1.009, 1.102] |
| All | GC | 522 | 450.93 | 1.158 [1.090, 1.240] |
| A | ZL | 169 | 149.73 | 1.129 [1.037, 1.236] |
| A | GC | 130 | 92.11 | 1.411 [1.255, 1.579] |
| B | ZL | 352 | 345.16 | 1.020 [.970, 1.074] |
| B | GC | 384 | 354.17 | 1.084 [1.023, 1.169] |

![Repeated marks by reading, section and hand](t735.svg)

## Do the readers mark the same lines?

Of the lines eligible in both readings, 821 had a mark in both.
Page rates predict about 642. The page-stratified odds ratio is
above one in each reported section and hand. Even if both readers
mark a line they may disagree about which gap is uncertain.

| Sample | Eligible lines | Both marked | Expected | GC marked given ZL mark | GC marked given no ZL mark | MH odds ratio (95% interval) |
|---|---:|---:|---:|---:|---:|---|
| All | 4,086 | 821 | 642.28 | 48.93% | 25.96% | 2.515 [2.165, 2.944] |
| A | 1,546 | 241 | 173.11 | 43.19% | 19.13% | 2.936 [2.289, 3.739] |
| B | 2,450 | 573 | 464.61 | 51.95% | 31.63% | 2.321 [1.895, 2.857] |

## Where marks occur

Each position is compared with all other eligible lines on the same pages.
First and final both include single-line paragraphs. Overall shares are
41.04% in ZL and 35.37% in GC. Page adjustment matters because pages can
have very different mixes of positions and marks.

| Position | ZL marked | ZL MH odds ratio (95% interval) | GC marked | GC MH odds ratio (95% interval) |
|---|---:|---|---:|---|
| First | 44.78% | 1.133 [.963, 1.342] | 37.50% | .885 [.755, 1.034] |
| Middle | 42.21% | 1.305 [1.123, 1.511] | 35.33% | 1.459 [1.263, 1.680] |
| Final | 33.10% | .591 [.496, .698] | 33.20% | .660 [.545, .780] |
| ZL drawing break | 39.19% | .980 [.715, 1.317] | 29.59% | 1.288 [.954, 1.750] |

Both readings have lower marking odds at paragraph ends and higher odds
in the middle. The drawing-break intervals include one. [T731](../t731/README.md)
asked a different question about final words within paragraph-final lines.

## Interpretation and checks

The cluster comparison fixes the number of chances for a mark on each
line. The agreement and position odds ratios stratify on page alone.
Longer lines can therefore raise both readers' chance of flagging a line.
The result cannot distinguish physical crowding, writing speed, particular
glyph sequences or shared reading difficulties. No image gaps were measured.
Only the pooled ratios and agreement enter the rule.

Count native periods and commas between consecutive pieces belonging to
fully readable groups, including commas within groups. A drawing break
contributes no gap. Use T711's groups and T727's readers. Keep each eligible
line in its original paragraph position and use ZL drawing breaks, section
and hand metadata for both readings. The frame includes ZL paragraph lines
outside sections A and B. Only the common eligible loci enter agreement.

Exchange each page's marks uniformly among that page's usable spaces
10,000 times. The ratio divides the observed total by the mean total over
exchanges. The exact check sums the hypergeometric probabilities of at
least two marks per line. Each page passed the predeclared simulation check.
Upper tails include ties with one added to numerator and denominator.
For each ratio and Mantel–Haenszel estimate, resample whole pages with
replacement 2,000 times and take the central 95% of estimates. The exchange
means stay fixed across page draws. Both stages use Random(735).

The original separator inventories matched T680. Toy examples checked
drawing breaks, unreadability, role overlap, exhaustive mark placements,
page multiplicity and odds. All odds matched T680's implementation.
A fresh process reproduced the tables byte for byte.

From the worktree root with NumPy and T727's data cache run

```sh
run_lines() {
    nice -n 10 ~/Source/negative-mass/.venv/bin/python3 -I -B scripts/t735_lines.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_lines control | diff -u results/t735/control.txt -
run_lines score | diff -u results/t735/tables.md -
nice -n 10 python3 -I -B scripts/t735_graph.py
```

Each deliberate fault stopped at its intended check.

| Option to `run_lines control` | Check |
|---|---|
| `--mutate=exchange` | Exact expectation |
| `--mutate=page` | Page denominator |
| `--mutate=odds` | Known association |
| `--mutate=edge` | Decision at one |
