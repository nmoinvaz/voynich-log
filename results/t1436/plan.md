# T1436 plan: recount T057 (F061)

Written before any count. Read so far for T057 and T045: `results/t057.md`, `results/t045.md`,
the T045 and T057 task rows, findings F049 and F061, and issue #1039.

## Data

`~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`, sha256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.

## Parse (blind pass)

T057's rule states only: end-glyph x start-glyph cells, pointwise MI times count, top 10 with
observed and expected, A and B. Every step below is this recount's own choice.

1. A page's language is `$L` in its header line. Pages that are not A or B are skipped.
2. Only paragraph loci (locus type starting with `P`). Continuation lines do not occur.
3. A locus line is one unit. No pair crosses a line.
4. Remove `<!...>` comments, `<%>` and `<$>`. Any other `<...>` tag, `<->` included, breaks words.
5. `[a:b:...]` takes the first reading. `{...}` keeps its letters. `'` is removed.
6. `.` and `,` both separate words. Letters are lowercased.
7. A word with any character outside a-z (`?`, `@nnn;`) is unreadable. It forms no pair, and its
   two neighbors are not paired with each other.
8. Glyphs: `cth ckh cph cfh ch sh` are one glyph each, matched first. Every other letter is one.
9. A pair is (last glyph of a word, first glyph of the next word).

## Counts

With N pairs per language, n_ij observed, n_i and n_j the marginals over those pairs:

- expected E = n_i n_j / N
- score = n_ij log2(n_ij / E)
- total MI = sum of scores / N, in bits
- share = score / (N x total MI)
- top 10 = highest score; most avoided = 5 lowest score. Ties break by (end, start).

## Checks, tolerances and decision

No value here is draw-based, so there are no standard errors. Each value passes only if mine,
formatted to the printed number of decimals, equals the printed text. Printed forms: MI 3
decimals, shares whole percent, observed and expected whole numbers, obs/exp 2 decimals in
`results/t057.md` and 1 decimal in F061.

All of these rows decide the verdict:

- pair counts 9,675 (A) and 20,572 (B); total MI .163 and .261 bits
- both top-10 tables: which cell sits at each rank, observed, expected, obs/exp, share
- both "most avoided" lists: which cells, in order, observed and expected
- F061: -y q- 19% / 44%; -o r- 10.8x (A); -o l- 9.4x / 5.0x; -s a- 4.7x / 6.0x; -y a- 99 vs 664
  in B; -n r- and -n k- among the avoided; in B's ranking -y q- is followed by -r a-, -n ch-, -n o-

`supported` if every row passes. `refuted` if one fails under the reviewed code's convention, or
under the logged-time loader if only that one reproduces; the failing cell is named. `undecided`
if a check cannot run.

After the blind counts are committed and pushed, T057's code is read. Each step it takes that
differs from or is missing above goes into `unstated.csv` with its effect, and the verdict is
judged under its convention.
