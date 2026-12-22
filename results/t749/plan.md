# T749 · Doubtful marks and the joined spelling

[Issue 352](https://github.com/nmoinvaz/voynich-log/issues/352).
Exploratory. Freeze before any measurement. Decide on the full
T735 sample with both readings. Report ZL3b-n first and GC2a beside it.

## Count and exposure

Use each reading's own eligible gaps on T735's ZL paragraph frame.
Recover adjacent readable pieces with T711 and check their gaps,
commas and atomic glyph classes against T735 and T745. Keep all
T745 pairs, including rare ones. At each native period or comma,
concatenate the normalized EVA spelling of the immediately adjacent
pieces, even in a comma chain. Ignore drawing breaks. Exclude a whole
comma group if any of its pieces is unreadable.

Count exact occurrences of this string among all readable paragraph
tokens of that reading on other pages. Use native tokenization, splitting
at both periods and commas. Subtract every occurrence on the focal page.
The lexical score is the natural logarithm of one plus this count.
Compare counts of at least five against zero. Omit one through four.

The issue's title mentions the pieces themselves. The deciding rule
specifies only the joined count. Keep it unrestricted. As a pooled
sensitivity check require each separate piece to occur at least once
on other pages. Also report A, B by ZL section and o before gallows
across sections. These filters affect focal gaps only. Freeze the
same other-page dictionary throughout resampling.

## Odds and uncertainty

For each page and T745 pair let a,b be marks and plain gaps with a
common joined spelling and c,d the same for an unseen spelling.
Use the Mantel–Haenszel ratio of the sum of ad/n to the sum of bc/n
over strata of size n. Compare to T680. Keep every page with at least
one gap in either comparison group. Draw whole pages with replacement
in first-seen order, summing the page contributions with multiplicity.
Use 2,000 choices draws from Random(749) reset per interval. Give
linear 2.5th and 97.5th percentiles. Keep positive over zero as infinity,
drop undefined zero over zero and report how often it occurs.

## Gate before any observed odds

Discard the observed placement of marks. In each pooled page and
pair stratum retain only n compared gaps, h common joins and m total
marks across both groups. As in T744 sample the number k of marked
common joins with probability proportional to

    choose(h,k) choose(n-h,m-k) 1.5^k

This plants conditional odds of 1.5. Recompute the exact null from
each copy's margins with unit odds. Check the expected number hm/n
and equal expected cross-products. Apply the same page bootstrap
and odds calculation to each copy. Use Random(1749) continuously for
20 copies of ZL then 20 of GC, in source order within each reading.
A detection requires the lower endpoint strictly above one. Require at
least 16 detections in each reading. If either falls short, commit the
gate, call untestable and stop without observed odds. Graph the gate.

Check chain handling, page exclusion, count thresholds, exposed mark
probabilities by exhaustive enumeration, MH odds, whole-page weights
and decision cutoffs on toys first. Retain runnable mutations. Check
gap inventories against the frozen studies. Commit the gate separately
before observed estimates. Require identical gate output on replay.

## Decision

If the gate passes, call lexical if both pooled intervals lie strictly
above one. Call ink only if both include one with upper endpoints
strictly below 1.5. Otherwise call mixed. These rule labels describe
an association with transcribed spellings. They cannot isolate the
physical origin of a doubtful space.
