## T374: does a word's end know what follows it? (voynich_20261028/data/IT2a-n.txt)

Conditional MI of the glyph and its position given the rest of the word; z against shuffling positions within each word head (1000 draws). Matched: line-final tokens subsampled to the pre-gap count (50 draws of 100). Paragraph edges left out. Controls inject a default end m at rate 0.3 before pen jumps.

| Text | Side | In-line vs line edge (n, z) | In-line vs gap (n, z) | Line edge vs gap (z) | Line edge at gap size: median z, 5th pct |
|---|---|---:|---:|---:|---:|
| Voynich A+B | end | 2588, 39.8 | 626, 7.9 | 3.0 | 17.4, 13.7 |
| Voynich A+B | start | 2862, 37.9 | 646, 8.1 | 7.8 | nan, nan |
| Voynich A | end | 949, 13.2 | 418, 6.5 | -0.1 | nan, nan |
| Voynich A | start | 1086, 16.2 | 444, 3.4 | 4.2 | nan, nan |
| Voynich B | end | 1561, 39.3 | 180, 3.8 | 3.5 | nan, nan |
| Voynich B | start | 1719, 34.3 | 178, 5.1 | 3.0 | nan, nan |
| Latin Bible in the Voynich's lines | end | 2860, 0.2 | 692, -0.4 | -0.7 | nan, nan |
| Latin Bible in the Voynich's lines | start | 2826, -0.7 | 660, 0.5 | -0.8 | nan, nan |
| Latin, default end before line ends and gaps | end | 2860, 73.1 | 692, 46.5 | -0.3 | nan, nan |
| Latin, default end before line ends and gaps | start | 2817, -0.9 | 652, 0.6 | -0.6 | nan, nan |
| Latin, default end before line ends only | end | 2860, 79.4 | 692, -0.4 | 6.2 | nan, nan |
| Latin, default end before line ends only | start | 2823, -0.6 | 653, 0.4 | -0.8 | nan, nan |

- Rule, fixed before the run: the plain control must stay under z 2 at line ends and gaps (end side); the line-and-gap injection must reach z >= 3 at both; the line-only injection z >= 3 at line ends and < 2 at gaps; else control-failed. Then Voynich A+B, end side: refuted (forward only) if line-end z < 2; undecided if line-end z >= 3 but the matched median is < 3 (no power at gaps); supported (ends written for the next stroke) if line-end and gap z >= 3 and gap z >= the matched 5th percentile; refuted (line-end habit) if line-end z >= 3 and gap z < 2; else undecided. Start-side rows, A and B rows are descriptive.
- Verdict: undecided
