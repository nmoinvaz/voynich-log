# T1051 · Recount of T833

[Issue 654](https://github.com/nmoinvaz/voynich-log/issues/654). Frozen before any check.

## Sources

Read before this plan: the #654 and #436 bodies, `results/t833/README.md` and `plan.md`,
and the T798 and T832 READMEs and plans, which the T833 plan points to. Not read: any
T833, T798, T832 or T442 script or any T833 table. Memory from earlier recounts holds
facts on the T442 reader (keeps `'`, reads only `f<n>r/v` pages, takes the first alternative).

## Blind pass

Own stdlib parser of `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`.

1. P locus: locus code whose type letter is P. Key is page and locus number.
2. Text: drop all `<...>` tags and comments; `[a:b]` gives the first reading; drop `{` `}`
   and keep the letters; `@NNN;` is one unit; `?` and `'` are units; drop `.`, `,` and spaces.
3. Matched line: the key is in both files and both streams are nonempty.
4. Flag: the two streams differ.
5. Pair: B directly follows A in the page's P list in both files, and both are matched.
6. ZL length: glyphs `cth|ckh|cph|cfh|ch|sh`, else one unit each. Bin `(n-1)//10`.
7. Stratum: page and bin. Mobile: a line in a stratum holding both flag values.
8. Section: ZL `$L`. Pooled includes all pages.
9. Exchange: exact expectation in fractions over the pairs; 9,999 shuffles with
   `random.Random(1051)`, the same draws for all rows; exact tail by a per-page
   dynamic program and convolution.

## Judgment

After the blind pass, read the reviewed code. Where the plan leaves a parse step unstated,
adopt its convention, list it in an unstated-steps table with its effect, and judge under it.
Conventions adopted then are fitted, not independent confirmation.

supported: for pooled, A and B, lines, differing, mobile, pairs and S equal the published
integers (4,118 1,661 3,445 3,911 711; 1,557 603 1,198 1,443 263; 2,466 1,005 2,177 2,383 419),
and both my exact and sampled null means are within 1 of 695.3, 252.4 and 415.2.
refuted: any of these fails under that reading, with the lines named. undecided: a check
cannot run. p-values are reported beside and do not decide. The NumPy gate is not rerun.

## Controls

A pair rule that bridges omitted lines must change the pair count or be reported as having
no effect. A toy with a missing line and a page break checks the exact tail against full
enumeration. Two runs must be byte-identical.
