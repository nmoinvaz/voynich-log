# T663 · Shortening before a line break

Fixed before counting or measuring #272. Use the 21 admitted witnesses
from [T652](../t652/candidates.md), the same physical blocks, normalized
letter tokens and split conventions. Keep manuscript identity, page and
block separate. A page is the source image (ALTO or PAGE XML), TEI surface,
or Herne Transkribus page. An image may include facing pages.

Take ZL3b-n, IT2a-n and GC2a from T659's inputs, the last via T442's
pooled EVA conversion. Work separately by reading and section. Keep
paragraph loci in source order. Split paragraphs at marked starts and
ends and page changes, as in T418c. Keep drawing-gap lines. Use whole
readable tokens and count EVA glyphs as in T659. Require the original
last word readable. Omit unreadable internal words. For the first-word
comparison also require the original first word readable.

## Eligibility

Never compare across block or paragraph boundaries. Treat a marked
pilcrow as a new paragraph. Drop a continued first fragment before
requiring four words. Exclude a line from the main comparison if the
following opener was dropped as a continuation. Exclude explicit
outgoing splits even at a block boundary. Use only explicit markers in
Berlin and Vienna, as in T652. Else use T641's reference frequencies
and punctuation rule with T652's vocabulary pools. For each Voynich
text use interior readable words in that section and transcription,
without inventing terminal punctuation. Do not infer across an
unreadable boundary. If the next original opener is unreadable, omit
the preceding line from the main test. Report losses.

## Statistic

Within each text use the population SD of all retained words on eligible
continuing lines. For each line subtract the mean length of its other
words from its final length, then divide by that SD. Average equally
over lines. Hold the scale fixed in all trials, bootstrap draws and
secondary samples. Bootstrap whole pages with replacement 2,000 times,
preserving each page's line weight. Use linearly interpolated 2.5% and
97.5% percentiles. For reproducibility initialize Random(663) separately
per text for shuffles and Random(1663) for plants. Use NumPy default_rng(663)
for page draws in each interval.

## Controls before observed D

Check a toy contrast, split direction, EVA units and page weighting.
Verify the T652 frozen sample and input hashes. For every text run
twenty independent shuffles, one uniform word permutation per eligible
line per trial, after sorting each line to conceal its actual order.
Require absolute mean D below 0.02 in at least 18 trials per text.
Also show the exact SD of the null mean implied by the line multisets.

On the same shuffled bases plant in both sections of each reading
and in B3, D3 and H1 (Latin, German and Middle Dutch, including marked
and inferred splits). Replace exactly 30% of final words rounded to the
nearest integer. Sample lines uniformly without replacement among those
allowing a word shorter by one text SD rounded to the nearest whole
unit, at least one. Sample a donor of that length from the same text.
An infeasible trial fails. The mean must drop by at least 0.2 and the
planted 95% page interval must lie below the unplanted mean in all
twenty trials in each selected text.

Show all controls. Keep deliberate mutations runnable. Stop before any
observed D on failure and graph the control results in that case.

## Decision if controls pass

Compare ZL A and B with the full range of manuscript means. Unusual if
both means are below the lowest manuscript mean and their upper
interval endpoints are below its lower endpoint. Ordinary if both
fall in the closed range of manuscript means. Otherwise between.
IT2a and GC2a are descriptive. Also show paragraph or block ends apart,
the first word against the rest on continuing lines, and each Voynich
continuing sample without m-final last words.
