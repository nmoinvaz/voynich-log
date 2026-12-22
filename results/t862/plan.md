# T862 · Do readers disagree more about plumes than loops?

Registered for #465 after T166, T383 and T653. This tests transcription consistency on comparable words.
Neither file is a reference truth.

Use T653's T442 reader and vx.glyphs on ZL3b-n and IT2a-n. Use the ZL A/B page map throughout.
Join unique numeric P keys by page and number. Keep equal token counts, counting unreadable tokens in
place and splitting on commas. Pair words by position and require both strings to match [a-z]+.
Bench gallows stay atomic. Map ch/sh to one family and k/t to another, keeping all other glyphs literal.
Keep word pairs whose whole mapped sequences agree. Count every family site once, including repeats.
A mismatch at a site means different original glyphs. Report coverage and both mismatch rates.

Pool A and B. Fix the two family sizes and total mismatches per page. Under uniform flag exchange
within each page, the number of plume mismatches is hypergeometric. Convolve independent page weights
with integer arithmetic. Test pooled plume mismatches X by the inclusive upper tail.
Supported at p <= .05, otherwise refuted at gated strength. Show A, B and the pool excluding lines
where either file has a comma separator as descriptive comparisons. Sites in a word may covary.

## Gate

Commit this plan first. Require self-copy zero, reader symmetry, multi-site and bench toys, an
exhaustive two-page check and rejection of a deliberate error. A fixture failure stops the run.
Freeze only the two opportunity counts and total flags per page before splitting real flags.
Use Random(862), sorted pages and independent draws from the exact pooled count weights.
For plants multiply each weight by 4^X. This integrates over every placement at fixed X.
The same p rule applies throughout.

| Arm | Trials | Required calls |
|---|---:|---:|
| Uniform | 200 | <=16 |
| Fourfold tilt | 200 | >=160 |

Failure of either bound means untestable. Commit gate artifacts before scoring. Verify frozen margins
on replay and report no observed split if the gate fails.
