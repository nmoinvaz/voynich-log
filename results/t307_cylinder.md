## T307: cylinder cipher with word-sized entries, and letter grids for a cross-shaped reading

Plaintext for controls: Pliny NH 20-27, 455954 letters. Detection: z(n) > 4.0.

### (a) Identical words at multiples of the disk count

| Text | Language layout | Disks | Entries per letter | Runs | z(true n) > 4 | Max z over n 3-15 (mean) | Best n (most common) |
|---|---|---:|---:|---:|---:|---:|---|
| Cylinder, disks in turn | A | 5 | 1 | 5 | 0/5 | 3.42 | 5 |
| Cylinder, disks in turn | A | 7 | 1 | 5 | 5/5 | 70.49 | 7 |
| Cylinder, disks in turn | A | 12 | 1 | 5 | 5/5 | 48.16 | 12 |
| Cylinder, disks in turn | A | 5 | 3 | 5 | 3/5 | 3.84 | 5 |
| Cylinder, disks in turn | A | 7 | 3 | 5 | 5/5 | 28.98 | 7 |
| Cylinder, disks in turn | A | 12 | 3 | 5 | 5/5 | 34.16 | 12 |
| Cylinder, disks reset each line | A | 5 | 1 | 5 | 5/5 | 5.73 | 5 |
| Cylinder, disks reset each line | A | 7 | 1 | 5 | 2/5 | 2.97 | 7 |
| Cylinder, disks reset each line | A | 12 | 1 | 5 | 0/5 | 1.81 | 5 |
| Cylinder, disks random disk | A | 7 | 1 | 20 | 1/20 (false alarms) | 1.40 | 8 |
| Voynich | A | ? | ? | 1 | - | 0.77 | 7 |
| Cylinder, disks in turn | B | 5 | 1 | 5 | 0/5 | 3.40 | 5 |
| Cylinder, disks in turn | B | 7 | 1 | 5 | 5/5 | 98.40 | 7 |
| Cylinder, disks in turn | B | 12 | 1 | 5 | 5/5 | 52.03 | 12 |
| Cylinder, disks in turn | B | 5 | 3 | 5 | 2/5 | 3.58 | 5 |
| Cylinder, disks in turn | B | 7 | 3 | 5 | 5/5 | 37.35 | 7 |
| Cylinder, disks in turn | B | 12 | 3 | 5 | 5/5 | 40.17 | 12 |
| Cylinder, disks reset each line | B | 5 | 1 | 5 | 5/5 | 11.34 | 5 |
| Cylinder, disks reset each line | B | 7 | 1 | 5 | 5/5 | 7.55 | 7 |
| Cylinder, disks reset each line | B | 12 | 1 | 5 | 0/5 | 1.31 | 11 |
| Cylinder, disks random disk | B | 7 | 1 | 20 | 0/20 (false alarms) | 1.27 | 8 |
| Voynich | B | ? | ? | 1 | - | 1.73 | 10 |

- Controls (positive detection 67% >= 90%; negative quiet 98% >= 90%): FAIL
- Voynich -> no verdict
- Voynich A identical-word rate by lag (x1000): 1:8.8 2:9.6 3:9.7 4:9.9 5:10.9 6:9.7 7:8.4 8:8.4 9:8.9 10:8.8 11:9.8 12:9.1 13:7.4 14:8.8 15:7.6 16:7.8 17:8.4 18:7.4 19:8.3 20:6.8 21:8.0 22:7.3 23:7.6 24:8.3 25:9.3 26:7.8 27:7.8 28:7.2 29:7.9 30:8.7 31:8.1 32:6.5
- Voynich A z by disk count: 3:+0.69 4:-0.82 5:+0.61 6:+0.35 7:+0.77 8:-0.26 9:-0.07 10:-0.55 11:+0.44 12:+0.39 13:-1.76 14:+0.74 15:+0.23
- Voynich B identical-word rate by lag (x1000): 1:8.4 2:10.6 3:9.0 4:10.2 5:7.9 6:9.1 7:8.9 8:7.7 9:7.8 10:9.5 11:7.6 12:7.2 13:8.2 14:7.6 15:8.7 16:7.6 17:8.6 18:7.5 19:8.0 20:8.9 21:8.1 22:7.7 23:7.5 24:7.5 25:8.3 26:8.1 27:7.7 28:7.8 29:6.8 30:7.2 31:7.8 32:6.9
- Voynich B z by disk count: 3:-0.59 4:+0.43 5:+1.29 6:-0.36 7:+0.24 8:-1.09 9:-0.86 10:+1.73 11:-0.48 12:-0.61 13:+0.77 14:-0.06 15:+0.88

### (b) Equal-length lines (letter grid)

Pages with >= 10 lines that are not paragraph-final: 130. Grid viable if >= 80% of those lines are within 1 glyph of the page's mode, or exactly at its modal word count.

| Section | Pages | Median share within 1 glyph of mode | Best page | Median share at modal word count | Best page | Median glyph-count CV | Pages viable |
|---|---:|---:|---|---:|---|---:|---:|
| A | 1 | 36% | f67r2 36% | 45% | f67r2 45% | 0.77 | 0 |
| B | 19 | 24% | f81v 56% | 29% | f77r 46% | 0.14 | 0 |
| C | 3 | 22% | f70r2 23% | 31% | f85r2 56% | 0.23 | 0 |
| H | 65 | 33% | f56v 71% | 33% | f20r 70% | 0.19 | 0 |
| P | 11 | 33% | f102r1 60% | 30% | f89v1 64% | 0.08 | 0 |
| S | 25 | 33% | f58r 47% | 32% | f58v 40% | 0.08 | 0 |
| T | 6 | 39% | f86v5 44% | 32% | f86v5 38% | 0.07 | 0 |
| all | 130 | 33% | f56v 71% | 33% | f20r 70% | 0.14 | 0 |

- Grid -> refuted (no generated controls: a Hrabanus-style grid scores 100% by construction)
