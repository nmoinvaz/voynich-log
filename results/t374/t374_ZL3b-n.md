## T374: does a word's end know what follows it? (voynich_20261028/data/ZL3b-n.txt)

Conditional MI of the glyph and its position given the rest of the word; z against shuffling positions within each word head (1000 draws). Matched: line-final tokens subsampled to the pre-gap count (50 draws of 100). Paragraph edges left out. Controls inject a default end m at rate 0.3 before pen jumps.

| Text | Side | In-line vs line edge (n, z) | In-line vs gap (n, z) | Line edge vs gap (z) | Line edge at gap size: median z, 5th pct |
|---|---|---:|---:|---:|---:|
| Voynich A+B | end | 2581, 40.1 | 577, 8.7 | 3.4 | 16.8, 13.4 |
| Voynich A+B | start | 2840, 39.9 | 603, 8.8 | 8.5 | nan, nan |
| Voynich A | end | 957, 14.7 | 372, 7.3 | 1.4 | nan, nan |
| Voynich A | start | 1092, 18.0 | 404, 4.8 | 5.5 | nan, nan |
| Voynich B | end | 1542, 36.3 | 178, 3.6 | 2.6 | nan, nan |
| Voynich B | start | 1688, 34.2 | 179, 4.8 | 3.2 | nan, nan |
| Latin Bible in the Voynich's lines | end | 2903, 0.3 | 645, 0.1 | 0.5 | nan, nan |
| Latin Bible in the Voynich's lines | start | 2898, -1.9 | 649, -0.5 | -1.7 | nan, nan |
| Latin, default end before line ends and gaps | end | 2903, 69.0 | 645, 39.9 | -0.3 | nan, nan |
| Latin, default end before line ends and gaps | start | 2895, -2.1 | 645, 0.3 | -0.9 | nan, nan |
| Latin, default end before line ends only | end | 2903, 76.9 | 645, 0.1 | 6.0 | nan, nan |
| Latin, default end before line ends only | start | 2899, -2.1 | 639, -0.4 | -1.7 | nan, nan |

- Rule, fixed before the run: the plain control must stay under z 2 at line ends and gaps (end side); the line-and-gap injection must reach z >= 3 at both; the line-only injection z >= 3 at line ends and < 2 at gaps; else control-failed. Then Voynich A+B, end side: refuted (forward only) if line-end z < 2; undecided if line-end z >= 3 but the matched median is < 3 (no power at gaps); supported (ends written for the next stroke) if line-end and gap z >= 3 and gap z >= the matched 5th percentile; refuted (line-end habit) if line-end z >= 3 and gap z < 2; else undecided. Start-side rows, A and B rows are descriptive.
- Verdict: undecided
