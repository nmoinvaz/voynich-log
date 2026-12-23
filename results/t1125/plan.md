# T1125 · Independent check of T482 diagram group counts

Frozen before accessing transcription data. Only test A decides. B is
descriptive and underpowered. No C, letter values, variants, T482 controls
or solver. Solver revision 73d38a1c for ledger provenance only.

T482 is from voynich-sprite (a159bb98). I saw the published plan and results.
T883 tested its locator patterns, T866 its word-count separators, and T904
classified its handling of question marks. I have not scored its composition
null. I inspected T482 and T459 for parser and tail conventions. I will list
omissions as plan defects. No reviewed code is run or imported.

## Sample

Read DATA/ivtff/ZL3b-n.txt and IT2a-n.txt. ZL headers define the same Z and
C diagram frame for both readings. Read numeric locus IDs, with an optional
locator flag from @ + = * & ~. A recognized non-L ends a run. A header
resets it. An @ starts a new run even after an L. Ignore unrecognized rows.
Each L counts once regardless of word count. Retain unlabeled pages in
coverage only. No text content enters either statistic.

## Exact comparison

Uniform positive ordered compositions preserve labels N and groups k on
each labeled page. Accumulate integer counts by appending parts, tracking
tens and a mask of sizes one through four. Check the number of compositions
against C(N−1,k−1). Convolve page counts for each statistic separately.
A counts all size-ten groups. B counts pages with all four small sizes in
any order. Exact tails include ties. Save rational results and page counts.

| Target | ZL3b | IT2a |
|---|---:|---:|
| Frame | 23 | 23 |
| Labeled pages | 17 | 16 |
| Groups required | 164 | descriptive |
| A observed | 8 | 8 |
| A published mean | 1.545 | 1.538 |
| A published p | .0002 | .0003 |
| A exact p below | .0167 | .05 |
| B observed | 0 | 0 |
| B published mean | .452 | .262 |
| B published p | 1.0000 | 1.0000 |

Match means within .0005 plus three exact null SDs divided by 100. Compare
each published p to the inclusive central 99.73% binomial count interval
for 10,000 draws at the exact tail. Take the smallest counts whose CDFs
reach .00135 and .99865. Apply (count + 1)/10001 and round to four decimals.
This checks compatibility with simulation, without trying to match its seed.

Supported on all required A numbers and frame checks, refuted on any miss
with a concrete case, undecided if blocked. F561 stays supported. No inference
about intent or independence of repeated layouts.

## Gate

Before any data, commit the parser, toys and passing table. Require exact
page, restart, interruption, planted ten and four-size cases. Compare against
all positive compositions through N=12, plus explicit two-ten cases.
Check convolution, tails, binomial bounds and rounding. Suppressing the @
restart must fail. Retain every failed comparison in the check output.
