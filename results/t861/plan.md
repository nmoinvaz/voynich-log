# T861 · Shared final glyphs of neighboring ring labels

[Issue 464](https://github.com/nmoinvaz/voynich-log/issues/464) at dc676737.
Use T542.read_file on T527's ZL3b-n file and its T527.clean labels.
Verify the original ordered ring inventory by page, type, size and
unreadable count against T527 controls and every locus ID against
T527.get_rings. Freeze labels in increasing clock angle with ties by
numeric locus number. Keep original positions, including unreadable
ones. Take consecutive pairs including last to first. Skip any touching
an unreadable position, without bridging it. Compare the final EVA
glyph of each label's last word. No opener or length scores.

For a ring with m readable labels, glyph multiplicities c and h eligible
edges, the exact expectation is h times sum of c(c−1) over m(m−1).
With no edges the contribution is zero. Sum observed and expected
counts across rings. Shuffle readable labels within each ring, leaving
unreadable positions fixed. Upper tail includes ties with one added to
numerator and denominator. An observed p at most .05 supports excess
matching. Otherwise refute at the gated strength. No inference about
the meaning or writing order of the labels.

## Gate before any observed neighbor matches

| Setting | Value |
|---|---:|
| Testable rings | 32 |
| Labels | 363 |
| Unreadable positions | 8 |
| Trials per arm | 100 |
| Rings grouped per plant | 16 |
| Exchanges per trial | 999 |
| Maximum negative calls | 10 |
| Minimum planted calls | 80 |
| Exchanges for observed test | 9,999 |

Exhaust a tied toy. Verify the closing edge, rotation, reversal, a
missing label, clock ties and a deliberate omission of the closing edge.
Use only unordered final-glyph counts, readable masks and ring geometry.
Permute each ring uniformly for negatives. For plants choose half the
rings uniformly without replacement each trial. Place equal finals in
blocks on readable slots in random block order with a random cyclic
shift. Shuffle all other rings uniformly. Verify every mask and margin.
Seed NumPy PCG64 with [861, arm, trial, purpose]. Arms from zero are
negative, plant and observed. Trial indices start at one, zero for
observed. Purpose zero generates samples and one null draws. Commit
the gate before scoring. A failed gate means untestable. Require
byte-identical replay.
