# T517 results

## Structure (counted before scoring)

Zodiac pages: 12. Testable rings (4+ loci of one type, all with clocks): zodiac 28 rings in 7 layout clusters; outside the zodiac 4 rings in 3 clusters.

Held-out rings:

| Cluster | Group (index, type, size) | Page | Start clock | Start angle |
|---|---|---|---|---:|
| f69r | 3, Ro, 22 | f69r | 09:15 | 277.5 |
| f69v | 2, Ri, 28 | f69v | 09:30 | 285 |
| f70r1 | 2, Ri, 9 | f70r1 | 09:30 | 285 |
| f70r1 | 4, Ri, 6 | f70r1 | 09:30 | 285 |

Non-zodiac runs of 4+ labels without a full set of clocks (untestable): f57v Ro x4 (0 clocks), f66r L0 x15 (0 clocks), f66r L0 x34 (0 clocks), f67r1 Ri x12 (0 clocks), f67r2 L0 x12 (0 clocks), f67r2 Ls x12 (0 clocks), f67r2 L0 x8 (0 clocks), f67v1 L0 x12 (0 clocks), f67v1 Ro x17 (0 clocks), f68r3 Ri x8 (0 clocks), f68r3 Ls x4 (0 clocks), f68v1 Ro x8 (0 clocks), f68v2 Ro x12 (0 clocks), f68v3 Ri x8 (0 clocks), f69r L0 x16 (0 clocks), f75v Lt x7 (0 clocks), f77r Lt x6 (0 clocks), f80r Ln x10 (0 clocks), f82r Ln x7 (0 clocks), fRos L0 x8 (0 clocks)

## Controls (synthetic ZL-format files read back through the same parser)

### Held-out layout (real non-zodiac rings and angles)

400 files per row; planted origin jitter +-15 degrees; start = label nearest the jittered origin.

| Files | Share with p < .05 |
|---|---:|
| planted shared origin | 1.000 |
| unplanted (copied layouts share a draw) | 0.050 |
| unplanted (independent) | 0.062 |

Pass (planted >= .90, unplanted <= .05): NO

### Zodiac layout (real zodiac rings and angles)

400 files per row; planted origin jitter +-15 degrees; start = label nearest the jittered origin.

| Files | Share with p < .05 |
|---|---:|
| planted shared origin | 1.000 |
| unplanted (copied layouts share a draw) | 0.043 |
| unplanted (independent) | 0.050 |

Pass (planted >= .90, unplanted <= .05): yes


Verdict: control-failed. Held-out rings not scored.
