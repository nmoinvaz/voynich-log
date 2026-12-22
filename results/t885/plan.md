# T885 · Do pages close with a short paragraph?

Issue #488. Use T784.load and eligible unchanged on ZL3b-n and IT2a-n in dl/ivtff.
Numeric folios with a hand from 1 through 5 and language A or B, outside quire 20, with at
least two paragraphs. T784 measured adjacent equality. F501 compared final lines.
Here the unit is one page and the measure is paragraph length in P lines.

X counts pages with the last paragraph strictly shorter than the page mean. Keep ties in
the denominator. Report the same count for the first paragraph beside it, descriptive only.
Shuffle lengths within each page. With k of n paragraphs below the mean the probability
for either single edge is k/n. Convolve independent Bernoulli weights for the inclusive
upper p. Both last-edge p <= .05 means supported, neither refuted at the gated strength,
one undecided. A failed gate means untestable. No intent or physical cause inferred.

## Gate before positions

Reproduce T784 pair totals. Verify the pilot SHA256 on the UTF-8 repr of sorted
(page, 1, n-1, k) tuples. The pilot used only these margins. Threefold and twofold
odds both cleared the power requirement. Use the smaller effect as filed.

| Reading | Pages | Variable | Pairs | SHA256 |
|---|---:|---:|---:|---|
| ZL3b | 131 | 119 | 251 | a9d32d35cd289f89386c778aa95eedcc1b3ed1fa59b515933b58ee16e4ed52e3 |
| IT2a | 136 | 127 | 282 | c6789305a014b3a001be257c3534615a120a5561ea6dba56f4c6112f6b3ec2c2 |

Exhaust toy permutations, test strict ties, require a swapped-end mutation to fail.
Random(885), ZL then IT, integer sampling from the exact law and then weights tilted by
2^X. Require both bounds on each arm and reading. Commit controls before measuring either edge.

| Arm | Exact probability | Calls in 200 |
|---|---:|---:|
| Null | ≤.05 | ≤16 |
| Double odds | ≥.80 | ≥160 |
