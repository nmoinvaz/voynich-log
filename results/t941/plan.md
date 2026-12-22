# T941 · Do readings disagree more on benched k and t?

[Issue 544](https://github.com/nmoinvaz/voynich-log/issues/544), base d52799c0.
Use T862.read on dl/ivtff ZL3b-n and IT2a-n and ZL's A/B map. Its T442
reader keeps the first alternative and brace contents, removes markup,
and splits on dots, commas, <-> and <~>. Match numeric P loci by page
and number, unique on each side. Require equal token counts including
unreadables. Compare by index without removing unreadable positions.

Require both words to match [a-z]+. Tokenize with vx.glyphs and require
exactly one of t, k, p, f, cth, ckh, cph or cfh in each word. Keep only
pairs with t/k in both readings or cth/ckh in both. Require identical
prefixes and suffixes after masking this one glyph. One matched word
pair gives one site. A mismatch is a different glyph at that site.

## Gate before splitting the mismatch counts

Freeze each stratum's number of benched sites, plain sites and combined
mismatches. A stratum is the page and whether the glyph begins its word.
The SHA256 of the UTF-8 repr of sorted ((page, int(initial)), bench,
plain, total) tuples must match the margins-only pilot, 390 strata,
a7ee41345b376b8441c58609b479a17b5e3302383c22573ba1d20b1538ad6672.

Require no mismatches on self-comparison and unchanged pooled margins on
reader exchange. Check glyph classes, contexts, extra gallows, token
positions, a deliberate masking error and exhaustive small strata. Compute
the exact inclusive upper tail with T862's hypergeometric convolution.
The critical count is 13. Weight the probability of X by 3^X for the
plant. Require exact size ≤ .05 and power ≥ .80. Use Random(941) once
with integer cumulative weights in ascending X order, 200 null draws
then 200 plants. Require ≤16 false calls and ≥160 recoveries. A miss
means control-failed. Commit the gate before tallying real mismatches
by class.

## Decision

Pool A and B. X counts bench mismatches. Exchange the mismatch flags
within each stratum, independently between strata. Supported if the
inclusive upper p ≤ .05, refuted otherwise at the tested strength.
Report both rates and A and B separately for context. The test is
conditional on both files recognizing the same form class. It cannot
measure missed benches, establish accuracy or assume independent readers.
