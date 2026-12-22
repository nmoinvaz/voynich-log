# T880 · Which disputed spellings do earlier readings support?

Issue #483 follows T442b, T753 and T847. Test FG2a and CD2a separately, without requiring GC2a.
Use T442b.load on the numeric P keys in dl/ivtff. Keep T442's boundaries at commas, <-> and <~>.
Use T442b.rendered with the archived pooled tables and lowercase all readings. Align only equal-count
lines. Unreadable tokens retain their slots.

Count each identical aligned a-z word once on every equal-count ZL3b/IT2a line, including lines
absent from the older file. For every differing a-z pair remove the entire page from both counts.
Exclude ties. Require the older line to have the same token count and the word to equal one of the
two candidates. Report exclusions. Repeat for pairs of equal glyph length under T409 beside.

On each page fix site count, count with ZL more frequent elsewhere, and count with the older reading
matching ZL. Include pages where the overlap is fixed. X counts sites where both hold. Exchange
older choices uniformly within each page. Convolve independent page hypergeometrics with integer
weights. Use the inclusive upper tail and report the share choosing the more frequent spelling
and its expectation. Both FG and CD positive at p <= .05 means supported. Neither means refuted at
the gated strength. One means undecided. Shared source material and conversion tables limit inference.
The more frequent reading could be correct. No claim about accuracy or editorial intent.

## Frozen margins

The preflight stored only margins and power. Page figures in the issue refer to pages with variable
overlap. Hash the UTF-8 representation of the sorted (page, ZL more frequent, IT more frequent,
older matches ZL) tuples.

| Reading | Sites | All pages | Variable | SHA256 |
|---|---:|---:|---:|---|
| FG2a | 661 | 165 | 74 | 011ce830b2e194553ca580dc3b12b011678ad452843100e6f8962e2f79b6b0b8 |
| CD2a | 298 | 93 | 32 | fa22e69bb905e078fe9b2bf293698e27c7a25d7b784f2a580ff06ef3e3bdb2ac |

## Controls

Reproduce T442b's pooled side rows before the new comparison. Verify the hashes. Test an exhaustive
toy, rank reversal after page removal, ties, both drawing marks, unreadable slots and reference
reversal. Omitting page removal must fail. Stop on a fixture error. Use Random(880), FG then CD,
sampling exact integer weights. Tilt each pooled weight by 4^X in the planted arm.

| Arm | Exact call probability | Required calls in 200 per file |
|---|---:|---:|
| Uniform | <=.05 | <=16 |
| Fourfold tilt | >=.80 | >=160 |

If either reading fails, stop as untestable. Commit the controls before measuring the overlap.
