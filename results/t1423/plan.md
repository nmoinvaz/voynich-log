# T1423 plan (recount of T206), fixed before any count

Inputs read: issue #1026, results/t206.md, the T204 section of results/t201_205.md, the T204 and T206 task rows, F206, F357, and ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt (format only). No T206 or T204 code.

## Parse

1. Page header `<fNN> <! ... $L=A|B ...>` gives the language. Pages without $L are left out.
2. Text lines: loci of generic type P (any subtype). `<%>` opens a paragraph, `<$>` closes it. A page header closes any open paragraph.
3. Cleaning: drop `<!...>`; `<->`, `<~>`, `<%>`, `<$>` become word breaks or nothing (the first two break words); `[a:b]` takes a; `{xyz}` either keeps its letters ("kept") or is deleted with its contents ("deleted"). Both loaders are run.
4. Split words on `.` and `,`. A word with any character outside a-z (`?`, `'`, `@nnn;`) is dropped.
5. Paragraphs with 3 or more locus lines. Then drop every word containing p or f. A line left empty is removed. A paragraph with no first line or no later line after this is left out.
6. The first line is the paragraph's first locus line. If it is emptied, the paragraph is left out (no promotion of a later line).
7. Glyphs: cth, ckh, cph, cfh, ch, sh are one glyph each; other letters one each. Word length is in glyphs. Pairs include edges `^x` and `x$`.

## Statistics

- P: pooled pair counts of the first lines. Q: pooled pair counts of later-line words, each word weighted by (share of its length among first-line words) / (share of its length among later words). Lengths absent from first lines get weight 0.
- JS in bits. Per-pair term 0.5 p log2(p/m) + 0.5 q log2(q/m), m = (p+q)/2.
- Top-5 share: sum of the 5 largest terms / JS. Edge-pair share: sum of terms of pairs holding ^ or $ / JS.
- Top 10 pairs ordered by term, ties by name. Rates are p and the reweighted q.
- Null: 1000 draws. In each paragraph one later line, uniform, is the first; the other later lines are the later set; the real first line is left out; weights are refitted each draw. A paragraph with one later line contributes it as first and nothing later. Median of the draws; 95th percentile = sorted[950].
- Seed 1423, one generator per language.

## Loader choice

The logged loader is judged (braces deleted, per the issue) if the exact values reproduce only under it; the kept-loader values are reported beside it. If the reviewed code, read after the commit, uses another convention, that convention is judged and listed in unstated.csv.

## Tolerances

- Exact values: the recount, rounded to the target's last printed digit, equals the target. JS 4 decimals; top-5 and edge shares 2 decimals; per-pair shares whole percent; rates 3 decimals; pair names and their order; verdicts.
- Draw-based values (null top-5 median and 95th, null edge median; A and B): |recount - target| <= 4 sqrt(SE_t^2 + SE_o^2) + 0.005. SE_o is a bootstrap of the own 1000 draws (2000 resamples, seed 1423). SE_t = SE_o sqrt(1000 / target draws), 1000 unless the code ran another count.

## Deciding rows

Every number and call in the results/t206.md table, its two top-10 lists and F357 (all in checks.csv marked deciding=yes). Paragraph counts (232 A, 417 B, from the T204 section) are diagnostics, not deciding.

## Decision

supported if every deciding value matches and the calls follow; refuted if one fails under the judged reading, with a concrete case; undecided if a check cannot run.
