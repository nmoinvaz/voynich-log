# T1208 plan · independent recount of T621 (#811)

Frozen before any count. Python 3.10.0, standard library, one process at below-normal priority.
Only `scripts/t1208_*` and `results/t1208/` are written. No decoding.

## Read before this plan

- Issue #811, the research AGENTS.md, T621's README, plan.md and t621.md.
- Rows F691, F401, F1144, F1179, F382 and F383 of findings.csv; rows T328, T374, T375, T621 and
  T1208 of tasks.csv; T1089's closing comment; file names in results/t374 and results/t375.
- My notes from earlier recounts, which record how other reviewed readers parse ZL.
- No script was opened.

## Blind reading (stage 1)

- ZL3b-n paragraph loci (P) on f<n>r/v pages with $L A or B. Comments are dropped, `[a:b]` takes
  the first reading, braces keep their letters, `.` and `,` split words, `<->` is a drawing gap.
- A word is kept if it holds only a-z and whole @nnn; codes. Glyphs are ch, sh, cth, ckh, cph,
  cfh, a single letter or one code. Words of one glyph are left out. Head = word less its end glyph.
- Position: line = last word of a line that does not end its paragraph; gap = word just before
  `<->`; inner = the rest. The last word of a paragraph is left out.
- Plume slots: each ch or sh in a kept word; head = the word with every sh written ch, plus the
  slot index. The slot takes the word's position.
- Excess of glyph g at a position: (observed - mean) / words at that position, the mean being the
  exact mean under permuting positions within a head. z = (observed - mean) / SD over 500
  permutations. Screen: share >= .02 and z >= 5, gap z >= 3 for replication.
- Controls with my seeds: positions shuffled within heads; then 10% of line words end in @175;,
  another disjoint 10% in @243;; in the plume sample every line sh becomes ch.

## Stage 2

Commit and push stage 1 output. Only then read the reviewed code. Every convention it settles
that the T621 documents leave open goes in the unstated-steps table with its effect. Numbers are
judged under the reviewed convention. Counts that depend on the reviewed seed (the control
tables) are replayed with that seed and draw order in my own code. If the reviewed centering is a
500-draw mean, +9.55 is judged by replaying its draws, and the exact-mean value is reported too.

## Tolerances

Exact: every count in t621.md and F691, and +9.55 points (line share of ch, two decimals).

Each z: s = SD (n-1) of that z over 40 independent replicates of 500 permutations, with seeds
Random("t1208:<table>:<glyph>:<replicate>"). Control replicates redraw the base shuffle and the
plant too. It matches if |published - mean of my 40| <= 3 s. The last column is the normal
approximation 3 sqrt((1 + z^2/2) / 500), for reference only; 3 s binds.

| # | Table | Glyph | Position | Published z | Tolerance | Approx. |
|---:|---|---|---|---:|---|---:|
| 1 | manuscript | m | line | +34.85 | 3 x s1 | 3.31 |
| 2 | manuscript | m | gap | +2.40 | 3 x s2 | 0.26 |
| 3 | manuscript | @175; | line | +2.68 | 3 x s3 | 0.29 |
| 4 | manuscript | @175; | gap | -0.13 | 3 x s4 | 0.13 |
| 5 | manuscript | ch | line | +4.56 | 3 x s5 | 0.45 |
| 6 | manuscript | ch | gap | +2.18 | 3 x s6 | 0.25 |
| 7 | manuscript | sh | line | -4.56 | 3 x s7 | 0.45 |
| 8 | manuscript | sh | gap | -2.18 | 3 x s8 | 0.25 |
| 9 | shuffled finals | @175; | line | -1.09 | 3 x s9 | 0.17 |
| 10 | shuffled finals | @175; | gap | -0.20 | 3 x s10 | 0.14 |
| 11 | planted finals | @175; | line | +28.82 | 3 x s11 | 2.74 |
| 12 | planted finals | @175; | gap | -1.18 | 3 x s12 | 0.17 |
| 13 | planted finals | @243; | line | +32.29 | 3 x s13 | 3.07 |
| 14 | planted finals | @243; | gap | -1.12 | 3 x s14 | 0.17 |
| 15 | shuffled plumes | ch | line | -1.15 | 3 x s15 | 0.17 |
| 16 | shuffled plumes | ch | gap | +1.62 | 3 x s16 | 0.20 |
| 17 | planted plumes | ch | line | +14.19 | 3 x s17 | 1.35 |
| 18 | planted plumes | ch | gap | +1.54 | 3 x s18 | 0.20 |

F691's ranges (planted finals z 28.8-32.3, planted plume 14.2) are rows 11, 13 and 17.

## Verdict

- supported: all exact values match and all 18 z are within tolerance.
- refuted: one fails under the reviewed reading; checks.csv gives the case as file:line.
- undecided: a check cannot run.

The compare script also gets one altered published count and one altered z, and must fail both.
Two full runs must be byte-identical.
