# T800 plan

Committed before any word was compared with the line above it. The rule is the filed one (issue #403, tasks.csv), with Random(800).

## Inputs

| Text | File | sha256 |
|---|---|---|
| ZL | ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a | IT2a-n.txt | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| Timm | timm_generated_text.txt (voynich-research, phase 6) | `75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2` |

## Choices the filed rule leaves open

Sent to the coordinator before this commit and approved as written.

1. Lines: every P locus. A paragraph runs from `<%>` to `<$>` on one page. Section and language come from that file's page header. The first reading of `[a:b]` is used. Braces and apostrophes are dropped. Dot, comma and `<->` split words. Each `@nnn;` is one unit. A word with `?` is neither a unit nor a match.
2. Chance: the share of the page's other P lines, not this one or the one above, holding a word within one edit. A word with fewer than 3 such lines drops.
3. Words from the end, line halves and B's 4-word minimum count the eligible words, those after the first without `?`. The second half is the last floor(n/2). Both B groups need 4 or more.
4. Fit: least squares on non-last lines' words: section x position (capped at 9), depth 2/3/4/5+, words from the end 0/1/2/3+, and a second-half flag.
5. A and B: analytic normal z, one-sided. A's mean and variance are those of exchanging which line of a paragraph is last (mean 0, variance the mean of u squared over the paragraph's lines, summed over paragraphs), as the coordinator asked.
6. Gate sizes, each arm's share q applied as p + q(1 - p): echo .10 (plant arm only); short linear .02 x (11 - words on the line), at least 0; step .10 at 7 words or fewer; pages above the median share of words on last lines .10; short paragraphs .4 / lines; deeper .015 x line, at most .3; later positions .02 x position (capped at 9); last two words .10; second half .10.
7. The gate runs on each file's units and must pass in both, else untestable.
8. Timm: a paragraph is a run ending in a line under 53 characters (as T439b3), a page is 29 lines, and runs crossing pages are dropped. Timm is not in the verdict.

## Gate (no real score yet)

Passed in both. Counts of 200 runs:

| Arm | ZL B | ZL A and B | IT2a B | IT2a A and B | Bar |
|---|---:|---:|---:|---:|---|
| end plant .10 over echo .10 | 175 | 151 | 187 | 162 | B >= 150 |
| short lines, linear | 3 | 2 | 0 | 0 | both <= 20 |
| short lines, 7 words or fewer | 2 | 2 | 5 | 4 | both <= 20 |
| pages with many last lines | 12 | 2 | 12 | 3 | both <= 20 |
| short paragraphs | 20 | 11 | 12 | 4 | both <= 20 |
| deeper lines | 9 | 0 | 23 | 1 | both <= 20 |
| later positions | 13 | 1 | 23 | 0 | both <= 20 |
| every line's last two words | 14 | 2 | 12 | 1 | both <= 20 |
| every line's second half | 12 | 0 | 16 | 0 | both <= 20 |
| no copying | 15 | 0 | 13 | 2 | beside |
| whole-line plant .05 | 17 | 17 | 14 | 14 | beside |

With nothing copied, B calls 6.5% to 7.5% of runs at a nominal 5%.
