# T1559: independent recount of T600 (plan, fixed before any count)

Issue #1162. Target: `results/t600/controls.md` and F683. No decoding of the manuscript.

## Sources read before this plan

`results/t600/` (plan, report, controls.json, controls.log), the T595 report and plan, the T600 and T595 task rows
and F683. No t600 or t595 script, import or task log. Some parse conventions below come from notes kept on
earlier recounts of other tasks, which described a shared line loader: words must be all a-z, brace letters are kept
from 2026-12-18 on, `<~>` is deleted, bench glyphs are one glyph, fRos is left out. They are marked (notes).

Data: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`, sha256 in `counts.json`. Standard library, `python3.14 -I -B`,
`nice -n 10`, one process. Solver at 73d38a1c, not used.

## Parse

1. Page header `<fN> <! ... $Q= $H= ...>`. Hand is `$H`. Hands 1, 2, 3 only.
2. Lines: every locus whose type starts with `P`, one line each. Labels, circles and radii are left out.
3. Cleaning, in order: `<!...>` comments, `<%>` and `<$>` removed; `<->` is a word break; `<~>` is deleted (notes);
   `[a:b]` gives `a`; braces removed, letters kept (notes); split at `.` and `,`; keep only words of a-z (notes), so a
   word with `?`, `'` or `@nnn;` is dropped and the gap closes. Empty lines are dropped.
4. Page order: quire letter, folio number, recto then verso, subpage digit. A page not named `fN[rv][n]` (fRos) is
   left out (notes).
5. Blocks: the hand's words in page order, cut into contiguous 1,000-word blocks; a line is cut at the block end; the
   tail is dropped. Pairs are adjacent words within one (cut) line.
6. Glyphs: `cth ckh cph cfh ch sh` are one glyph each, every other letter is one (notes).

## Statistics

- Edge excess of a block: mutual information in bits between the last glyph of a word and the first glyph of the next,
  over the within-line pairs, minus its mean over 20 shuffles of the second glyphs across all pairs of the block,
  `random.Random(0)` per block. The report names `gates.edge_excess` and does not define it: this is a guess.
- Spearman rho of block index against block value (average ranks on ties).
- p: (1 + hits) / 2,001 over 2,000 permutations of the values, `Random(600)`, hits = rho >= observed.
- Control 1: `Random(6001)`, 200 draws; each shuffles a fresh copy of hand 1's pages in binding order, then blocks.
- Control 2: `Random(6000)`, 200 draws. Share for block b of B is 0.5 b / (B - 1). A hand-1 line belongs to the block
  holding its first word; with that probability it is replaced by a random hand-2 line of the same word count (kept if
  there is none). 2b: each word is replaced, with its block's share, by a random hand-2 word. One generator per arm.
- Summaries over draws: median (mean of the two middle values); 5% and 95% as `sorted[int(q n)]`; population SD;
  `|rho| < .3` and `< .65` strict; `rho >= .6` with a 1e-9 slack (rho = .6 is attainable on 10 blocks).
- Block edge mean and SD in control 1: over all 2,000 block values. Hand-2 mean: mean of its binding-order blocks.
- Exact null for 10 blocks: all 10! orders.
- Hands 1 to 3 are not scored, as in T600: no rho or p is computed for their binding-order series. The rho and p
  routines are checked on known-answer inputs (monotone series, and the exact null).

## Tolerances

- Exact (match exactly): pages, words and blocks per hand.
- Exact-null values against T600's 200,000-draw values (.61, .036, 95th percentile .55, F683's .615) are draw-based:
  4 sqrt(p (1 - p) / 200,000) plus half the last printed digit; for the percentile, the band is half the
  last digit plus one rho step (1/165). "SD about .33" must equal the exact SD to two digits.
- Every other value: within 4 sqrt(SE_target^2 + SE_own^2) plus half the last printed digit of `controls.md`.
  Both runs have n = 200 until the code shows otherwise.
  - Shares: SE = sqrt(p (1 - p) / n), each from its own p; if either p is 0 or 1, both from
    pbar = (hits_target + hits_own + 1) / (n_target + n_own + 2).
  - Median, 5%, 95%, SD: bootstrap SE over my 200 draws (2,000 resamples, `Random(1559)`), used for both runs.
  - Edge values: SE^2 = var over draws / 200 (0 with no draws) + shuffle noise, where one block's noise is
    var(20 shuffle MIs) / 20, averaged over the blocks in the value and divided by their number. Used for both runs.
- Block 1 of control 2 has share 0, so it is the unaltered first block.
- A value that depends on set or dict order is reported over hash seeds 0 to 4. None is planned to.
- Values only in `controls.json` are reported beside and decide nothing.

## Deciding rows

Every number in F683, every number in `controls.md` and `controls.log`, and the two gate outcomes (control 1 fails,
control 2 passes) with the call that follows (control-failed, hands not scored).

**supported** if every deciding value matches and the gates and call follow; **refuted** if one fails, with a concrete
case; **undecided** if a check cannot run. Steps the report leaves open are settled by the reviewed code after my
counts are committed, listed in `unstated.csv`, and judged under its convention. Blind values are kept beside.
