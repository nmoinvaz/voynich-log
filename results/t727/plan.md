# T727 · How uncertain gaps affect word length

## Reader check before outcomes

The premise of [#330](https://github.com/nmoinvaz/voynich-log/issues/330)
is wrong for T667 words. T442 splits at periods and commas. T659 reads
the resulting tokens separately. T663 and T667 keep those lengths. An
uncertain space cannot be inside a T667 word. Test this on a toy line
through the parser. The proposed explanation by existing joined words
therefore fails literally. The following exploratory comparison was agreed
before measurement.

## Contrast

Keep T667 Main (continuing last), T704 i First (continuing first) and
T667 Final (paragraph last), with their original filters. ZL decides and
GC uses its own corresponding samples beside it. Hold the original full
section SD from Main fixed. Check T667's original intervals and sample
sizes in both readings. Reproduce T723's gate and observations before
measuring the changes.

After any leading split removal use T711's joined groups. Commas join
pieces, periods and drawing gaps separate groups. Count glyphs before
joining. A group containing any unreadable piece is unreadable. Keep
the original target slot. For (a) and (b) require a readable target
group and another readable group. Do not apply the four-word filter a
second time. Report losses and retain the original full baseline.

For (a) a marked target group has a comma at its inward edge in the
split reading, after the first piece or before the last. Compare its
indicator with the fraction of other readable groups on the same line
containing any comma join. Count a chain once. Average equally across
lines. As a separate check compare the target-adjacent gap directly with
other readable adjacent gaps on the line. Skip lines with no comparator
gap. Never span unreadability.

For (b) compare split and joined D on those paired lines. Keep the
original readable pieces in the split version. Also show the joined
minus split change. A target is uncertain-space driven by the adapted
rule only if the group difference interval is strictly above zero and
the split and joined D intervals are strictly on opposite sides of half
the original full D. Equality fails either condition. Evaluate separately
per section and target, with no pooling. This is a sensitivity check.

For (c) keep original boundaries. On each reading's eligible loci,
use T723's clean flags by original locus, treating any missing as
nonclean. From the complement remove lines with a comma in any of
the three original readings, even when also unreadable. Use the
cleaned IVTFF text and native separators. Show both samples and the
number missing alignment. Verify that the retained lines plus those
removed recover the complement mean.

Use paired 2,000 whole-page draws with Random(727) restarted for each
sample, first-seen page order and choices with replacement. Compute
line-weighted means and the 2.5th and 97.5th percentiles. Test planted
joins on both sides, chains, drawing gaps, unreadability, removal despite
overlapping exclusions, page multiplicities and the strict decision
before observations. Stop on failed checks. Keep deliberate faults.
