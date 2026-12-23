# T1530 · Recount plan for T698

Written before any count. Sources read: results/t698/, results/t665/, the registered plans and
reports of T632, T637, T641, T643, T644, T652 and T658 that T665 builds on, the T698 and T665
task rows, F787, and only the opening docstring of each reviewed script.

## What is counted

The ten manuscripts F1, D3, H1, H3, H4, H5, H7, H11, H12, H13 and ZL3b. For each: blocks,
lines, opening classes, eligible directed pairs, exact means, the 1.33x target, its maximum,
feasibility and exact raw p, detections in 20 planted shuffles, powered pairs, the gate, and
the observed count, ratio, raw p and BH call of every eligible pair.

## Parse steps

1. F1: ALTO files of BnF fr. 412 (chocomufin copies excluded). MainZone or unlabeled blocks,
   default, main or unlabeled lines. Vocabulary pooled over F1, F2, B1, B2 interior words.
2. D3: TEI `line` elements of each `surface` in page zones. Drop expan, ex, note, del and pc.
   Drop a first word carrying `prev`, or one after a line ending in a hyphen mark.
3. H: manuscript_data_metadata.xlsx, Middle Dutch paragraph or unlabeled regions of the named
   works, one block per region, lines split at newlines. Vocabulary pooled over H1 to H13.
4. Tokens: NFD, combining marks removed, case folded, runs of letters. Split filter as in
   T641: predecessor ends in - or =; or joined form attested internally and more often than the
   initial token; or initial token unattested internally and predecessor lacks end punctuation
   (. ! ? ; : or middle dot). Predecessor is the previous line of the block.
5. ZL3b: P lines grouped by page, new paragraph at a page change, @ or <%>. First readable word,
   first alternative. Classes q ch sh o d y s t k p f other (ckh cth cph cfh as k t p f).
   Braces are computed both ways (contents kept and deleted).
6. Classes for manuscripts: 11 most common first letters over kept lines, ties by code point.

## Test

First, second and last line of a block stay; the others exchange within the block. Pairs of
different classes with exact mean at least 5 are eligible. The pmf of each pair count is exact
(closed-form inclusion-exclusion per block, convolved over blocks in floating point). Raw p is
twice the smaller inclusive tail, capped at 1. BH at .05 over all eligible pairs.

Plant: target = 1.33 x mean, rounded half up. Random(658) reset per manuscript. 20 shuffled
texts per pair conditional on the target count. A pair whose own raw p at target exceeds .05
cannot pass BH and gets 0 without sampling. Detection = planted pair passes BH, in excess.
Pair passes at 16/20. Manuscript passes with at least 16 passing pairs. Draws per pair: 20.

## Tolerances

- Exact: blocks, lines, eligible, feasible, count with target p <= .05, observed counts, class
  lists and BH calls match exactly. Means, maxima, targets, ratios and analytic p values match
  to the last printed digit (they involve no draws).
- Detections out of 20: |difference| <= 4*sqrt(2*pbar(1-pbar)/20) + 0.5, with
  pbar = (hits_target + hits_own + 1)/42.
- Powered-pair count of a text: each pair's pass chance is P(Bin(20, pbar) >= 16);
  SE of one run's count is sqrt(sum pi(1-pi)); |difference| <= 4*sqrt(2)*SE + 0.5.

## Deciding rows and rule

Deciding: every number in F787 and in the report's tables (eligible, powered, O/E >= 1.33, of
those powered, BH excess, the ten pairs and their raw p, ZL eligible, feasible, target p <= .05,
powered, the five ZL pairs' detections, the eleven gate statuses, six set aside) and the call
under T698's priority table. Per-pair gate and observed rows are reported as supporting checks.

supported: every deciding value matches and the gate outcomes and call follow. refuted: a
deciding value fails, with the concrete case. undecided: a check cannot run. Where a step proves
unstated, the reviewed code's convention is read after the first pass is pushed, listed in
unstated.csv and judged under it.
