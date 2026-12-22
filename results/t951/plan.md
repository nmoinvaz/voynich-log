# T951 plan: do Voynich word types form word classes? (#554)

The rule is the one in #554. Seeds are `Random(f'951:{label}')`. No manuscript z has been computed.

## Statistic

As in the pilot code. Targets are the 300 commonest types. Contexts are the 80 commonest types and "other". A word's place key is (min(place in line, 5), min(places from the end, 3)). Expected counts come from the target's place keys and the pooled neighbor shares at each key. Each cell is (observed - expected) / sqrt(expected + .5). Rows are scaled to unit vectors.

For each target, take the 10 most alike on the left among targets that differ in both first and last unit. Their mean likeness on the right, minus the mean over all eligible targets, is one score. Average over targets and over both sides. z is that value against 100 within-line shuffles.

**Gap in the filing.** #554 says the differences are "scaled to unit vectors" and does not mention the division by sqrt(expected + .5). The pilot divided, and its table is in the issue, so the verdict does too. The form without the division is reported beside as `z_literal`.

## Fixed here before any run

- Lines: P loci of pages with `$L` B (A beside), gaps and commas as spaces, read by `t865_alternation.parse` from `dl/ivtff`. Words with unreadable signs are dropped.
- Units: EVA is `ch|sh|[a-z]`. Words of natural text and controls use the same pattern when all ASCII, else single letters.
- "Laid on the manuscript's B line lengths": control words are cut, in order, into lines of ZL3b B's line lengths, using ZL3b B's word count.
- Natural text: `t884_reader.bible_tokens`, 19 languages (`t859_surprisal.NAT`), 5 stretches each. Pass needs 67 of 95.
- Timm: the first words of each of the 20 texts, laid on the same lines. Pass allows 2.
- Manuscript plants are built for each reading from that reading's own B lines, and each must pass in each reading.
  - Every plant starts from the words shuffled within line.
  - Junction: a Gaussian table over (last unit, next first unit), weight exp(1.5 T).
  - Place: each type gets a Gaussian place; the line is sorted by place plus unit-sd noise.
  - Length tie: greedy order with weight exp(-b |length difference|). The tie is the adjacent length correlation minus its within-line shuffle mean.
  - Gallows: greedy order with weight exp(b) for the same gallows kind (p or f, t, k). The ratio is the same-kind share of adjacent gallows pairs over its within-line shuffle mean.
  - b is the smallest step of .05 at which the mean over the 20 seeds reaches the tie of .12 or the ratio of 1.2. Only that measure is consulted, never z.
  - Planted classes: 8 classes, one per type at random, a Gaussian 8 x 8 table, weight exp(1.5 T).
- A gate failure gives control-failed, and the manuscript is not scored.

## Beside, no verdict

Currier A, run units (`ch|sh|e+|i+|[a-z]`), Naibbe, flat and 6:3:1 homophone word codes (third stretch of each Bible), and Timm's texts in their own lines.
