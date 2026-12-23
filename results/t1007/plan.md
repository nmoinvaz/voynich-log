# T1007 · Lines marked unreadable by page quarter

Frozen for [#610](https://github.com/nmoinvaz/voynich-log/issues/610).
Are running lines with an explicit question mark more frequent in the
outer quarters of a page than in the middle? A line's rank is a proxy
for height. The marks alone cannot establish damage.

## Sample

Use T442's IVTFF reader unchanged for ZL3b-n and IT2a-n separately.
Keep ordinary pages matching `f[0-9]+[rv]` except f101r and f101v,
following T741. Require at least eight P records. In native file order
take the first and last floor(n/4) P records as top and bottom. Pool
these as outer. The remainder is middle. Rank before excluding empty
records. Do not use labels, circular or radial text.

One unit is a nonempty P line. Give it one flag if any native unit is
`?`, regardless of repetition. T442 uses the first alternative, retains
letters inside braces, strips comments and tags, and splits on dots,
commas and both drawing gaps. Length is the sum of native token lengths.
A high code is one unit. Keep length bands 1–10, 11–20 and so on.
Stratify by page, length band and presence of the explicit paragraph
end `<$>`. Only informative strata decide. Report full and informative
counts, top and bottom separately, as descriptive.

## Exact test

Hold fixed each stratum's counts a outer, b middle and d flagged.
Use strata with a and b positive and 0 < d < a+b. X counts outer flags
there. Under exchangeability give x flags in the outer bands weight
C(a,x) C(b,d−x). Convolve via T862. Use the inclusive upper tail.
Call a reading if p ≤ .05. Both calls support, one is undecided, neither
refutes at the gated threefold odds only. The two readings share pages.

## Gate before observing X

Use SHA-256 of the UTF-8 Python repr of all sorted pilot tuples
((page, zero-based length band, end bit), a, b, d), including fixed cells.

| File | Pilot digest | Informative cells | Flags | Cutoff |
|---|---|---:|---:|---:|
| ZL3b | 40019af922cbe2f0e5369d1d522f44aad61e739eee7daea71857ec96b32d07c5 | 42 | 56 | 33 |
| IT2a | 2e5c1610f187299f4e0c2128437e8f1fe07ee42b80fb31463565c89329c89e41 | 29 | 37 | 23 |

Check every placement of three marked lines on a synthetic nine-record
page with one empty record and repeat after reversal. Check length bands,
paragraph ends, page exclusions and exact tails. Both a misplaced quarter
and a dropped mark must fail.

Use Random(1007) once. Run ZL then IT, null then plant within each,
200 integer draws per arm from the exact cumulative weights in ascending
X order. Multiply each weight by 3^X for the plant. Require null size
≤ .05 and ≤ 14 null calls, power ≥ .80 and ≥ 160 plant calls per
reading. A gate miss means control-failed. The pilot union bound on
an accidental stop is .0055. Commit the passing controls before any
real split. Replay each stage byte for byte.
