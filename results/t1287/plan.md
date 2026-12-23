# T1287 plan: recount of T599 (written before any count)

Inputs read so far: issue #890, `results/t599/plan.md`, `results/t599/t599.md`, row F674 of
`findings.csv`, the head of `dl/ivtff/ZL3b-n.txt`. No script of T599, T595 or their helpers
(`t464_lib`, `vx`) is opened before the blind pass is pushed.

## Steps

1. Parse `ZL3b-n.txt`. Strip inline comments and `<%>` `<$>`. `<->` and `<~>` split, `.` splits,
   commas join, `[a:b]` reads `a`, braces are removed, `@NNN;` and `?` stay as unreadable marks.
2. Glyphs: `cth ckh cph cfh ch sh` are one glyph each, every other letter is one glyph.
3. Running text: words of `P*` loci, a word with a character outside a-z dropped alone.
4. Labels: words of `L*` loci, a locus with any such word dropped whole.
5. Herbal first words: per page with `$I=H`, the first word of the first `P*` locus; page dropped if
   that word is not a-z. Their pool is section H running text without those tokens.
6. J: share of one-off types of a set that cut between glyphs into two words, each seen 5 or more
   times in the pool outside the set.
7. Null: 1,000 `random.sample` draws of the set's size from the pool in file order, one
   `Random(599)` per set. p = (1 + draws with J >= set J) / 1001. Median, and 2.5 and 97.5 percentiles
   by linear interpolation. Also per draw: one-off types per token and split one-offs per token.
8. Controls: planted (`Random(5990)`, `len // 2` of the sorted label one-off types, parts drawn from the
   sorted common types, a join already in the set redrawn) and calibration (`Random(5991)` afresh for
   each size, 200 samples each).
9. Reported items: part lengths, one cut per word (largest rarer-part count, leftmost), commonest
   parts, the three sensitivity checks, gallows shares (first letter in `tkpf`), dropped pages,
   whole running text.
10. Two runs, compared with `cmp`.

## Tolerances

- Exact values (counts, and shares or means computed from counts without draws): equal after rounding
  to the precision T599 prints.
- Draw-based values: `|T599 - mine| <= 3 * SE + half a unit of T599's last printed digit`.
  - median and percentiles: SE is the standard deviation of that statistic over 2,000 bootstrap
    resamples of my 1,000 draw values (`Random(12870)`).
  - p from k of 1,000 draws: `q = (k + 1) / 1002`, SE = `sqrt(q * (1 - q) / 1000)`.
  - calibration count c of 200: `q = (c + 1) / 202`, SE = `sqrt(200 * q * (1 - q))`, in counts.
  - planted J: SE is the standard deviation of J over 200 further plantings (`Random(12871)`).

## Deciding rows

- Labels and herbal first words: tokens, one-off types, split, J, null median, null 2.5 and 97.5
  percentiles, p.
- Pool sizes and common types: all running text and section H.
- Labels' one-off types per token, and the matched null median of that share (64.6% against 48.0%).
- Control gates: planted p < .01, and calibration between 4 and 16 of 200 at both sizes (pass or not).
- T599's verdict under its own rule from my numbers.

All other numbers are checked and reported, and do not decide.

## Decision rule (issue #890)

supported if every deciding value matches; refuted if one fails under the reviewed code's convention,
with the concrete case; undecided if a check cannot run. A parse step that T599's plan leaves unstated
is listed in `unstated.csv`, and judged under the reviewed code's convention once the blind pass is pushed.
