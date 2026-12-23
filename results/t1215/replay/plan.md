# T742 · Do the opening pairs hold in the FSG and Currier transcriptions?

Frozen before any FG2a or CD2a seven-pair count. `freeze.txt` records the sha256 of this
file, the script, the map and the gates; `score` refuses to run if they changed.

## Question

T658 found seven directed pairs between the openers of neighboring paragraph lines: y>o, y>d,
o>q, d>q, s>q, q>ch, q>sh. They hold in ZL3b, IT2a and GC2a, which are all EVA readings.
FG2a (First Study Group, Reeds' FSG alphabet) and CD2a (Currier) read the glyphs in their own
alphabets. If the pairs belong to the writing and not to the EVA readings, both should show them.
Part b asks whether CD2a's own drawing gaps give a second reading of T721's restart tie.

## What favors it, what refutes it

* Favors: in both FG2a and CD2a the total is above its page-exchange expectation (O/E > 1) at
  p < .05, with the map check and the gate passed.
* Strongest alternative: the pairs come from how the EVA readers resolve line-initial glyphs
  (ZL, IT2a and GC2a share a lineage of EVA conventions), so a reading in another alphabet shows
  nothing. A reading that is testable and shows O/E <= 1 or p >= .05 supports it.
* Caveat that the test cannot remove: the paragraph marks (`<%>`, `<$>`, `@`) in FG2a and CD2a were
  added by the editor of the IVTFF files (F520), not by the transcribers. Which lines count as
  continuing paragraph lines is therefore the editor's, and for CD2a it follows ZL (F520: CD2a
  sides with ZL). The test measures only the transcribed first glyphs under that frame.
* Can the data deliver both outcomes? Yes, if the gate passes: a binomial plant at 1.37 is
  detected in at least 16 of 20 trials. If not, the reading is untestable and nothing is claimed.

## Units and statistic (T658, T343, T721)

* Rows are T343's margin rows: for each pair of consecutive lines of one paragraph on one
  page, `(page, class of the line above's opener, class of this line's opener)`. The line below
  must not start a paragraph and the line above must not end one. Pages without an `$L=A|B`
  header are dropped. Only paragraph loci (`P*`) count.
* Class is T658's twelve-class first-glyph class (`t658_screen.classify`; bench gallows ckh,
  cth, cph, cfh map to k, t, p, f).
* Statistic: the count of rows whose pair is one of the seven. Null: exchange the lower
  openers within each page (10,000 draws, `Random(742)`), exact expectation from the page
  margins (T705's `total`, `expected`, `exchanged`). p is the inclusive upper tail. O/E is
  observed over exact expectation. Interval: 2,000 whole-page bootstrap draws
  (`numpy.random.default_rng(742)`, T721's `bootstrap`), 2.5 and 97.5 percentiles.
* Hold: p < .05 and O/E > 1.

## Map from the native alphabets

Only the first unit of a line-initial token is mapped; nothing else in the token is read.

* Units: one character, or one `@nnn;` code. For FG2a the gallows plus Z pairs DZ, HZ, PZ, FZ
  are one unit (T442b).
* Table: T442b's pooled table (`results/t442/t442b_tables.json`, FG, CD, GC). The unit's EVA
  string gives the glyph: first glyph of `vx.glyphs(string)`. A unit that is `?`, an `@` code,
  absent from the table or mapped to `?` is unmapped.
* A token whose first unit is unmapped is skipped, as ZL's loader skips a token with a rare
  glyph; the line's opener is the next token with a mapped first unit, and a gap flag stays
  pending across a skipped token (T328's rule). A line with no such token is dropped.
* The map is printed in the report.

### Map check

* Lines: paragraph loci (`P*`) present in ZL3b and in the native file with the same token count
  (all tokens, mapped or not). Reference token: the first token of the ZL line, if it is plain
  a-z.
* Share: lines where the native opener's class equals ZL's, over the aligned lines whose ZL first
  token is plain. Primary share counts an unmapped native first unit as a disagreement. Classes
  for the check: y, o, d, s, q, ch, sh, other (t, k, p, f fold into other). The twelve-class
  share is shown beside it.
* Stop and report a reading if its primary share is under .85. No seven-pair total is scored for
  it.
* Reference lines: the same check for GC2a through the same code, and for IT2a against ZL.

## Controls, run first, kept whether or not they pass

1. ZL3b through this script's own reader (EVA units, no table) gives the same margin rows as
   T343's `pairs` on `t328.lines`, and the seven-pair total is 647, T658's ZL3b count (sum of
   its seven rows: 94 + 114 + 130 + 119 + 75 + 63 + 52).
2. IT2a through T343's rows gives 648 (T658's seven IT2a rows: 134 + 123 + 90 + 110 + 76 + 62 +
   53).
3. GC2a through the native path (T442b's GC table, first unit only) gives a seven-pair total
   within 5% of 629 (T658's GC2a count: 128 + 115 + 93 + 107 + 74 + 62 + 50) and a map-check
   share of at least .85.
4. ZL3b post-stem total through this script's reader is 49 against exact E 31.4 (T721).

If any control fails, report control-failed and score nothing for FG2a or CD2a.
Controls 1, 2 and 4 are published values for ZL and IT2a. Control 3 is a published value for
GC2a on its own route and tests the native path.

## Gate (T739's binomial plant, 20 trials)

Run on exchanged data only, for each reading's rows, before any observed total is computed:

* Null: exchange within page, 10,000 draws, `Random(742)`; cut is the smallest total with
  inclusive upper tail < .05. The null mean must match the exact expectation within four
  standard errors.
* Each trial: a fresh exchange of the reading's rows; target total drawn from
  Binomial(n, min(1, 1.37 E / n)) where n is the row count and E the exact expectation; plant
  by T708's `plant` (swaps of lower openers within page). Detected if the plant completed and
  the planted total reaches the cut.
* Untestable if fewer than 16 of 20 detect. Also report completed plants and false positives
  among 20 unplanted exchanges.
* The gate prints n, E, cut and detections. It never computes the observed total.

## Decision

Per reading (FG2a, CD2a): map check below .85 -> map-failed; gate under 16 -> untestable;
p < .05 and O/E > 1 -> holds; otherwise does not hold.

Overall: controls failed -> control-failed. Both readings hold -> favored. A reading that is
testable and does not hold -> refuted as stated (the pairs are not in both). Otherwise
undecided; both untestable or map-failed -> untestable.

## Part b: CD2a's drawing gaps

A gap is a `<->` between tokens inside a paragraph line (`<~>` is a join, not a gap). Count
every CD2a gap and the share that sit at a ZL gap locus. Primary locus: the same `page.line`
holds at least one ZL `<->`. Beside it, the stricter share: same line and the same token index
(tokens before the gap), and the share on lines with equal token counts.

* Decision on the primary share only. 90% or more: the gaps are copied from ZL; report the share
  and stop part b.
* Under 90%: score T721's restart total on CD2a's own gaps: for each pair of consecutive
  paragraph lines that both have a gap, the first word after the first gap in each line (T343's
  `post` rows, class from the first unit), same statistic, null, interval, gate (binomial plant
  at 1.37, 20 trials, untestable under 16) and hold rule as above. The gate is committed before
  the total. A strictly identical reading for ZL3b (49 against 31.4) is control 4.

## Reference values for the figure (exploratory labels)

The figure shows O/E with intervals for ZL3b, IT2a, GC2a, FG2a and CD2a, all through the same
page-exchange code. T711 reports odds ratios for uncertain joins, not pair O/E, so GC2a's and
IT2a's O/E here are recomputed, not taken from T711. These two are references, not tests of
the hypothesis.

## Seeds and runs

`Random(742)` for nulls, plants and the gate; `default_rng(742)` for the bootstrap. Run:
`cd ~/v/vr && nice -n 10 uv run -q --no-project --with numpy python -I -B -u ~/w345/scripts/t742_pairs.py . ~/w345/dl/bible ~/w345/scripts ~/w345/dl ~/w345/results/t742 PHASE`
with PHASE one of `fixture`, `pre`, `freeze`, `score`, `report`. Phases run one process each.
