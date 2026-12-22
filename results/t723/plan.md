# T723 · Word length on lines with unanimous readings

[Issue 326](https://github.com/nmoinvaz/voynich-log/issues/326). Freeze before counting.
Use ZL3b-n as the reference for section, paragraph position, split filtering
and the ordered samples. Keep T667 Main (last of a continuing line), T704
variant i First (first of a continuing line, including paragraph starts)
and T667 Final (last of a paragraph). Keep the full ZL section population
SD over all eligible Main words fixed throughout, including the controls.

## Agreement and controls

Match by T653's paragraph locus, page and number. Use the original full
line before trimming any split. Require identical nonempty sequences of
fully readable EVA words in ZL, IT2a and converted GC2a, and no uncertain
space (comma) in any reading. A marked drawing gap and a period both
separate words. Check commas in cleaned IVTFF text too, including edge
marks. Keep T442's treatment of alternatives. Report missing loci separately
from aligned nonclean lines. The full complement includes both. Give clean
shares on all paragraph-text lines and each eligible sample.

Check T653's counts and the full ZL ordered inventories. Before gating,
reproduce all six published full-sample means and original page intervals
through T667 and T704. Use their unrounded full estimates for the plants.
Check a shifted word boundary with the same letters, an internal spelling
change, unreadability, an uncertain space in each reading, page multiplicity,
both plant directions, threshold ties and the decision on toys. Keep
deliberate faults runnable. Stop on a failed check.

## Gate and estimates

D is the target glyph length minus the mean of other readable lengths
on the same line, divided by the fixed SD. Average equally over lines.
Restart Random(723) per sample. Use choices with replacement on pages in
first-seen order, as many draws per replicate as pages. Retain all lines
with page multiplicity. Use 2,000 replicates and linearly interpolated
2.5th and 97.5th percentiles.

For each clean sample restart Random(663) and shuffle sorted line lengths
within each line on 20 trials as in T693. Add half the full section and
position D times the fixed SD to each shuffled target length. Verify the
exact D shift. Count whether the page interval lies strictly on the planted
side of zero, with unplanted counts beside. Require at least 16 detections.
An empty sample is untestable. Commit the gate table before computing clean
or complement D. Recompute and compare it byte for byte before scoring.
Verify that weighted subgroup estimates reconstruct the original means.

## Decisions

Only testable cells with a published full-text interval excluding zero
decide. A Main and rows below the gate are descriptive. For each position,
no deciding section means untestable. Holds requires all deciding intervals
to exclude zero with the full sign. Fades requires all deciding intervals
to contain zero and all absolute estimates to be strictly below half the
absolute full values. Otherwise mixed. Show each clean and complement
estimate regardless of power. Agreement is a selection criterion. It cannot
detect shared transcription errors or separate the effects of line selection
from the effects of transcription.

## Alignment clarification before gating

The initial inventory check caught fully legible one-token lines that
T653 excludes for lack of a second position. The audit found this was the
only discrepancy. As agreed with the coordinator, after missing loci,
classify any line with just one token in any reading as a nonaligned
singleton. These cannot qualify as clean. The ZL samples still use their
original eligibility rules. No plant or clean estimate had run.
