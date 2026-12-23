# T1064 · Independent real-table recount of T781

[Issue 667](https://github.com/nmoinvaz/voynich-log/issues/667) ·
[Reference table](../t781/t781.md) · [Original plan](../t781/plan.md)

I checked comment stability in T783. T781 was another runner's study.
No imports of original code. Use fresh standard-library parsing, analytical
permutation variances and the specified random stream. I inspected the
reviewed source for choices absent from the plan. List these in the report.

## Decision

| Reading | Arm | Set | Paragraphs | Features | Statistic | p |
|---|---|---|---:|---:|---:|---:|
| ZL3b | Points | Words | 214 | 120 | 143.7 | .0693 |
| ZL3b | Points | Bigrams | 214 | 108 | 102.2 | .5818 |
| ZL3b | Dot | Words | 191 | 116 | 141.9 | .0216 |
| ZL3b | Dot | Bigrams | 191 | 104 | 80.9 | .9043 |
| IT2a | Points | Words | 214 | 120 | 143.1 | .0724 |
| IT2a | Points | Bigrams | 214 | 109 | 98.0 | .6888 |
| IT2a | Dot | Words | 191 | 107 | 121.4 | .1435 |
| IT2a | Dot | Bigrams | 191 | 105 | 82.9 | .8672 |

Supported if counts match exactly, statistic errors are at most .05 and
p errors at most .00005, with no ZL row passing .0125. Confirmation in
IT2a requires p at most .05 on the same test. Refuted on any miss.
Undecided if a comparison cannot run. T781 stays exploratory.
No independent power study is claimed.

## Checks and computation

Commit before any real count. Exclude ambiguous point notes. Require
centered columns, exact statistics on every permutation of a tiny points
page, all joint page flips on planted two-paragraph pages and rejection
of a centering mutation.

Build starred paragraphs from ZL alone. Use each reading's text at those
loci. Keep the two frames separate. Require a feature count of 10 for
words, 20 for character bigrams including word edges. Subtract the
paragraph word count times the page rate from each feature count. For
each feature, sum over pages the finite-population variance of the residual
sum for a class the size of the observed class. Use that denominator for
both designs. Sum squared class totals divided by variances above 1e−9.

Use Random(781) per reading. Generate 10,000 draws per design in page
order, points first then dots, sharing the draws between feature sets.
Shuffle points within each page. Flip dot assignments as a page unit.
Use the inclusive upper tail with tolerance 1e−9 and a plus-one correction.
Compare all generated files byte for byte on replay.
