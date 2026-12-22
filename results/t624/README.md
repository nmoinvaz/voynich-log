# T624 · Near-variant preferences in herbal A and B

One-edit neighbors reverse their frequency ranking between A and B **less** often than matched
random neighbors. In each transcription, no shuffled graph gave as few reversals as the text.
This goes against the proposed excess for frequent, multi-glyph cores. The test leaves out short
and rare forms. Also, two neighboring spellings need not represent the same word. Shared glyphs,
topics and page-level habits could all affect these counts.

The [registered rule](plan.md) and [result table](t624.md) give the denominators and thresholds.
The two transcriptions cover the same leaves. Their agreement checks sensitivity to transcription.
The artificial examples use isolated pairs with strong contrasts. They check the calculation but
do not establish power for subtle effects among overlapping pairs.

## Reproduce

Run from the voynich-log worktree with standard local checkout paths.

```sh
nice -n 10 python3 -I -B scripts/t624_variants.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
```

Append `--mutate=no-plant` to replace the plant with shuffled preferences. This produced zero
detections and stopped the run before loading the manuscript.
