# T860 · Direction of i-run disagreements

[Issue 463](https://github.com/nmoinvaz/voynich-log/issues/463) at 46d0ca06.
T412b published the unsigned rate only. Compare exactly its ZL3b and IT2a
pairs, using the original loaders and T412b.agreement selection. Pages need
equal retained line counts. Pair those lines in order, require equal counts
of retained words, and compare the same word index. Require one contiguous
i run per word with an identical remaining glyph frame. Cap the length at
four before any comparison. Count a disagreement once regardless of size.

Freeze only comparable and discordant totals by page. Test first on
synthetic signs. Require exact reproduction of T412b's denominator and
rounded unsigned rate, self-copy zero, reversal and tied absolute tails
against exhaustive enumeration. Check the cap and a deliberate mutation.

| Quantity | Value |
|---|---:|
| Comparable positions | 3,866 |
| Rounded unsigned rate | .018 |
| Trials per arm | 200 |
| Probability ZL longer on each synthetic page | .50, .85, .15 |
| Maximum false calls | 16 |
| Minimum correct detections per plant | 160 |
| Two-sided p threshold | .05 |

Use Random(860) in listed arm order and lexicographic page order. Each
page with discordances gets a single sign for all its discordances in
each trial. Failure makes the test untestable. Commit controls and
unsigned inventory before any manuscript direction.

D counts ZL-longer words minus IT2a-longer words. Exchange the reader
labels independently by whole page. Convolve the distributions of each
page's signed contribution, counting ties in the two-sided absolute tail.
An exact p at most .05 supports a directional imbalance. Otherwise refute
at the gated strength. The primary test pools A and B. Report each beside.

For the separate numeric alignment check use ZL A/B P keys present in both
readings with identical positive raw token counts, retaining unreadable
slots. Require readability only at the paired focal position, then apply
the same frame and cap rules. This is a separate sample. No other run
types or outcomes. Do not infer which reading is correct. Require
byte-identical replay.
