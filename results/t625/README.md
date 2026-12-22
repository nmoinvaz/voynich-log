# T625 · Paragraph openings in the star section

**No detected seven-paragraph recurrence.** Each transcription has one pair of identical
opening words seven paragraphs apart. Within-page shuffles predict about one. Removing
both end glyphs also gives no excess. See [all counts and controls](t625.md).

This extends the [earlier line-spacing study](../t386/summary.md) to a specific pattern
in paragraph openings. The reader keeps the first readable word of each paragraph
in section S, in transcription order. It skips missing cores without closing the gap.
More than half of the eligible comparisons cross pages. Different paragraph boundaries,
a restart on each page, other periods or a different position for the repeated word
could give different results. The test cannot identify a planet or interpret a word.

## Checks

The [fixed rule](plan.md) caught every injected cycle. Removing the plant stopped both
readings before scoring. The synthetic example checked page crossings and missing cores.
The controls use a strong exact recurrence. They provide no detection limit for weaker
or interrupted cycles. The SD is over shuffles of paragraph order within pages.
The two transcriptions describe the same manuscript. A second process reproduced all rows.

From the voynich-log worktree with standard checkout locations, run

```sh
nice -n 10 python3 -I -B scripts/t625_cycle.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t625/t625.md -
```

Use `--mutate=no-plant` on the Python command alone to reproduce the control failure.
