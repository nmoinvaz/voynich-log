# T888 · Plain gallows at the heads of longer paragraphs

Issue #491. T760 examined successive starts. T784 compared adjacent sizes. Here the
unit is a paragraph with an explicit start on a numeric A/B page in T760.marked.
Apply T760.paragraphs to each reading. Count P lines in each paragraph. Discard the
first explicit paragraph on each page before filtering for T760.classify in p, f, k, t.
Exclude benches and ornate forms. Keep pages with at least two surviving paragraphs.

Long means strictly above the mean of the retained lengths on that page. X counts long
paragraphs opening with p or f. Exchange p/f against k/t within each page, keeping both
margins fixed. Convolve the page hypergeometrics for the inclusive upper tail.
Both p <= .05 means supported, neither refuted at the gated strength, one undecided.
Repeat excluding quire 20 using ZL's Q=T page map for both readings, descriptive only.
F968 shows that a missing final start can merge paragraphs, so compare the readings
without treating them as independent or inferring scribal intent.

## Gate

Verify SHA256 on the UTF-8 repr of sorted (page, long, other, p/f) tuples. The pilot used
only margins. Stronger effects also passed, so the filed rule tests twice the odds.

| File | Pages | Variable | SHA256 |
|---|---:|---:|---|
| ZL | 70 | 44 | 3a954233c40dba08efcf16d2d562a5de180655ee3424bd1906b188ccdb9933f7 |
| IT2a | 77 | 47 | 5def87c79928e99b91c5699aeb151cab76831aaa1812e5841aa9e38dd22a977c |

Exhaust toy permutations. Check first-head removal before filtering, a length tie and
a bench. Mutations to admit ties or benches must fail. Random(888), ZL then IT,
integer draws from the null then the same weights multiplied by 2^X. Both bounds
required on each arm per file, otherwise untestable. Commit controls before scoring.

| Arm | Exact probability | Calls in 200 |
|---|---:|---:|
| Null | ≤.05 | ≤16 |
| Double odds | ≥.80 | ≥160 |
