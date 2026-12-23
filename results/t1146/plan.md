# T1146 · Independent recount of the primary T435 clock table

Issue #749. F491 remains exploratory. No S71, hour profile or word arms.
The unscripted ar count in F1208 remains unresolved. No solver (revision
73d38a1c). Use only DATA/ivtff/ZL3b-n.txt and IT2a-n.txt, standard library,
no reviewed imports.

I did not write T435 or parent T432. I tested their parser paths in T866,
inspected locator patterns in T883, classified T435 in T904 and inventoried
the word reader in T1017. I worked on these pages in T1125, T1130 and
T1131. I saw the T432 readers, T435 table and T1129 replay report. I read
the relevant T435 and T432 conventions to fill missing details before the
fixtures. I had not previously scored their room or rank statistics.

## Frozen comparisons

Require exactly 20 rings and 258 labels per reading. Match each mean
within-ring Spearman correlation within .0005 of its published value.

| Length against | ZL3b rho | ZL3b p | IT2a rho | IT2a p |
|---|---:|---:|---:|---:|
| Room | .266 | .0002 | .280 | .0002 |
| Order given room | .133 | .0308 | .108 | .0666 |
| Room given order | .165 | .0092 | .183 | .0044 |

Use ZL Lz loci in file order, @ or page change starts a ring. Use ZL
clocks and numeric page/locus keys in both readings. Drop missing clock
or empty glyph rows in each reading before requiring at least eight.
Remove tags, choose first bracket branches and keep lowercase letters
only. Collapse ch, sh and c[tkpf]h. Use the mean of adjacent forward
clock gaps modulo 720 minutes. Endpoints take the sole adjacent gap.
For adjusted comparisons regress each variable on the control with an
intercept, then rank both residual series. Average ties, score constant
series as zero. Weight rings equally.

For each reading use a separate Random("1146 "+reading) stream. Redraw
5,000 independent permutations of lengths within rings and share each
draw across the three statistics. Count upper tails including ties.
Recover the unique old count whose plus-one p rounds to the printed
four decimals. Conditional on the sum of the two counts, take the central
99.9% hypergeometric interval with two equal samples of 5,000. Use the
smallest counts reaching CDF .0005 and .9995 inclusive. This rule for
all six p comparisons bounds family false failure by .006.

Before data commit passing fixtures for the parser, clock wrap, endpoints,
ties, room and order plants, complete tiny permutations, hit recovery and
intervals. The mutation removes wrap and must fail. Support reproduction
on all matches, refute any miss with details, undecided if blocked. List
unstated conventions as plan defects. No seed or rule changes after scoring.
