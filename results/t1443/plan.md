# T1443 · B first lines and shared endings in slot two

Base `9420c8e19f4d4b145d0691624d6a02fede6f9ec7`. Before counting
use only #1046, results/t207_208.md:15–25, tasks.csv:209 and
findings.csv:360. Push this plan before counting. Commit toy checks
before manuscript scores. Commit the first pass before inspecting
the original code or its dependencies.

## Deciding values

Every printed occurrence of a sample size, observed or planted rate,
reference mean, p, test outcome and call below decides. Check the
design constants against the reviewed source. The control has priority.

| Source | Set | n | Pair rate | Reference | p | Other |
|---|---|---:|---:|---:|---:|---|
| report:17 | slot two | 74 | | | | 1000 draws |
| report:21 | slot two | 74 | .0596 | .0769 | .903 | |
| report:22 | planted | 74 | .1137 | .0769 | .022 | 30% |
| report:24–25 | control | | | | | failed, control-failed |
| F359 prose | slot two | 74 | .060 | .077 | .90 | less than reference |
| F359 prose | planted | | | | .022 | 30% |
| F359 evidence | slot two | 74 | .0596 | .0769 | .903 | |
| F359 evidence | planted | | .1137 | | .022 | |
| F359 | control | | | | | 30%, failed, control-failed |

Use the unrounded planted p < .01 as the gate. On failure the final
call must be control-failed. Otherwise support if the observed rate
is at least 1.2 times the reference mean and p < .01, refute if
p >= .05, else undecided. Support the recount only if all deciding
values match and the outcome follows. Refute on a deciding mismatch
under the reviewed reading with a concrete case. Report undecided if
a required check cannot run. This is a measurement of layout and
endings only.

## Blind reconstruction

Read DATA/ivtff/ZL3b-n.txt in file order. Retain numeric panels
with $L=B and nonempty P lines. Choose first bracket readings,
split at drawing gaps, dots and uncertain commas, strip tags,
retain braced letters, and discard words outside lowercase a–z.
Tokenize cth, ckh, cph, cfh, ch and sh before single glyphs.
Begin a paragraph on a page change, @ or <%>. Count exact glyph
tuples across every retained B position before selecting one-offs.

Index surviving words from one. On each paragraph's first line
select position 2 even if last. For comparison select positions
3 onward excluding the last. Provisionally exclude any token with
a p or f glyph in either pool. Keep compound glyphs distinct.
Require two glyphs for an ending. Match by full glyph length.
For each target in encounter order choose one reference uniformly
with replacement from its length bin. If a bin is empty use the
nearest available length with shorter first on a tie and log it.

Estimate the pair rate as the fraction of unordered distinct index
pairs with equal final two glyphs. Include within-page pairs and
repeated selections as separate indices. Draw 1000 reference samples
using seed 1443. Use one common null for both rows. Compare with an
inclusive upper tail, adding one to hits and draws. For the plant use
a separate seed 1443 to sample round(.30 n) distinct indices and
replace the last three glyphs with e d y, or the whole word if
shorter. Keep the original slots and reference lengths. Report the
control first and the observed comparison descriptively even if
the control fails.

After committing the blind counts recover the actual paragraph,
slot, filter, matching, seeding, plant and tail conventions. Audit
their effects. Judge with the reviewed rule including its actual
draw count. Compare brace retention with deletion and judge under
the logged reader if required. The fixed planted set has an exact
rate conditional on its construction.

## Tolerances

* Counts, design constants and calls exact. Deterministic pair rates
  match to the last printed digit, half units .00005 at four decimals
  and .0005 at three. No allowance for sampling word pairs.
* For a reference mean add 4 hypot(SE_target, SE_own) to .00005
  (four places) or .0005 (three). SE_own is the sample standard
  deviation of drawn rates divided by sqrt(n_own). Use the same
  formula for p with half units .0005 at three decimals or .005
  at two and SE_own = sqrt(p_own (1−p_own)/n_own). For each use
  SE_target = SE_own sqrt(n_own/n_target) if unreported.
* For a simulated p or share at zero, one or 1/(n+1) in either
  run take q = (hits_target + hits_own + 1)/(n_target + n_own + 2)
  and use sqrt(q(1−q)/n) for each run. Use the exact target hits
  if available, otherwise the nearest implied count and disclose
  ambiguity. Require passing toys, failing mutations and byte-identical
  reruns. Preserve the source audit and comparisons separately.
