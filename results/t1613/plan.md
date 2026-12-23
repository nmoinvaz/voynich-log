# T1613 plan: does ring text, written with no margins, show the line drift?

Written before any ring statistic is computed. Only locus lists and markup were inspected.
Measure only; no decoding. Scripts: `scripts/t1613_ring_drift.py`. Outputs: `results/t1613/`.

## Question

Feaster (ICVM 2022; T1600/T1607) reports that, in paragraph lines, words starting `ch`, `o` or
holding `t` sit further right than their twins starting `sh`, `qo` or holding `k` (ZL3b D +.0542,
+.0335, +.0389). Ring text has no left or right margin.

* H_margin: the drift follows the hand's place against the margins (room saving). Ring words show none.
* H_load: the drift follows glyphs written since the start (pen load, unit of text). Ring words show
  it from the ring's start.

Rings are few, so the test has limited power. The positive control measures that power and gates
each pair. A null result on an underpowered pair is reported as undecided, not as refutation.

## Data and parse

* Data: `DL/ivtff/IT2a-n.txt` (deciding), `DL/ivtff/ZL3b-n.txt` (exploratory). Path is a command-line
  argument; GC2a is not used.
* Locus lines: `<fNN.N,TYPE>` + text. Ring loci: type starts with `@C` or `+C`. Radial loci: type
  starts with `@R` (only `@Ri`, `@Ro` exist).
* Markup: `<!...>` comments removed. `<%>` and `<$>` removed. `<->` and `<~>` (drawing gaps) and `,`
  (uncertain space) are read as word breaks. ZL `[a:b]` takes the first alternative `a`. ZL `{..}`
  keeps its contents as one ligature glyph. `@NNN;` (rare-glyph code) is one glyph and its word is
  kept. Words are split on `.`. Empty words are dropped.
* Glyph units for the count: `cth ckh cph cfh ch sh` are one glyph each; `@NNN;` is one glyph; any other
  character is one glyph. Secondary count (not deciding): one unit per character.
* Words containing `?` or `!` are dropped from the token lists. They stay in the ring for ordering
  and glyph counts (each `?` is one glyph), since the pen still wrote something there.

## Units

* Ring (primary, deciding): one locus (`@C` or `+C`). Each is one closed circle of text with no
  margin. Its words are read in the order the transcription gives them. The transcription prints a
  ring as one line, so that order is the written order.
* A ring can span several loci in the transcription: an `@C` locus followed by `+C` loci
  (f57v.2-5, f67r1.5-7, f70r1.2-3, f70r2.15-18). The primary reading counts each locus as its own
  ring, because each is a separate circle with its own start.
* Alternative reading (not deciding): chains, an `@C` locus joined to the `+C` loci after it, one unit
  per chain. Reported beside the primary. If the two readings give different verdicts, both are
  reported.
* A ring with fewer than 3 words contributes no tokens, since its first and last words are dropped.
* Position of a word = glyphs written before it in its ring (all words, `?` words included) divided
  by the ring's glyph total. First and last word of each ring are dropped from the tokens. They stay
  fixed in the shuffle and the glyph total.

## Forms and pairs

Forms are over all tokens (no twin pairs). A tokens minus B tokens of the mean position:

| pair | A | B | paragraph D |
|---|---|---|---|
| ch/sh | word starts `ch` | word starts `sh` | +.0542 |
| o/qo | word starts `o` | word starts `qo` | +.0335 |
| t/k | holds `t`, no `k` | holds `k`, no `t` | +.0389 |

Words holding both `t` and `k` are dropped from the t/k pair only. Initial `ch` means the two glyphs
`c`,`h` (not `cth`, `ckh`, `cph`, `cfh`). Statistic S = mean(pos of A tokens) - mean(pos of B tokens),
pooled over all rings. Sign convention: the paragraph lines' sign is positive.

A pair with fewer than 10 tokens in either form is undecided (a plant cannot be built on it).

## Null

1,000 shuffles, seed 1613. In each, the middle words of every ring (all but first and last) are
permuted, and the positions and S are recomputed. Rings are processed in file order from one
`random.Random(1613)`. The null depends only on each ring's multiset of words, not their order.
Percentile q_p is the sorted null value at index int(p x 1000) (q99 = index 990, q95 = index 950).
A pair passes at level p when S_obs > q_p (strict). One-sided p = (1 + #null >= S_obs) / 1001.

## Positive control (scored first)

Per pair, separately. A planted copy: each ring's middle words get key u (uniform 0..1) plus
+delta/2 for A tokens, -delta/2 for B tokens (0 for all others), and are ordered by key. First and
last words stay fixed. delta is set by bisection (40 steps, 400 common-random-number draws per step,
seed 1613000) so that the mean of S over planted draws minus the mean of S over the unplanted null
equals the pair's paragraph D (+.0542, +.0335, +.0389 from ZL3b). Calibration touches only the
ring word multisets, not the written order.

Then 20 planted draws (seeds 1613001..1613020). Gate: S_planted > q99 of the null in at least 18 of 20.
A pair that misses is undecided and its manuscript value is not computed. Also reported, not a gate:
20 unplanted draws (seeds 1613101..1613120) and how many pass q99. More than 2 would mean the null is
miscalibrated and is flagged.

The control runs separately for IT2a (gating the deciding verdict) and ZL3b (gating its exploratory
rows).

## Manuscript score (only after the control output is written)

For each decidable pair: S_obs, null mean and sd, q95, q99, one-sided p, pass99, pass95, the mean
position of A and of B, ring count, and token count per form. Rings with at least 3 words are counted
as rings used; all ring loci are counted as rings found.

## Decision rule (IT2a deciding)

* undecided: fewer than 2 pairs are decidable (the label control-failed is added when a pair missed its gate).
* supported (drift without margins): at least 2 decidable pairs pass q99 with the positive sign.
* refuted: no decidable pair passes q95.
* mixed: otherwise.

ZL3b is reported the same way, labeled exploratory. Neither dataset changes the other's verdict.

## Radial text (not deciding)

Same S and the same null on `@R` loci, each locus one unit (most have 1 to 3 words, so few tokens
survive the first/last drop). Counts are reported. No control and no verdict.

## Extra reported rows (not deciding, fixed here)

* chains instead of loci;
* per-character glyph counts;
* IT2a without f57v (its letter-by-letter rings are not ordinary words).

## Reproducibility

Run the scored stage twice and compare bytes. Run with PYTHONHASHSEED 0 to 4 and report the spread
(the script sorts everything, so none is expected). Commands and exit codes go in `README.md`.

## Where the plan may be wrong

Position is measured from the start of each word, so a long word sits slightly earlier at equal rank.
The null shuffles carry that bias, so it cancels in the comparison. Whether a ring's written order is
the transcription's order is not testable here. If the plan proves wrong, both readings are reported.
