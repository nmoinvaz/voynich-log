## T308: cylinder cipher with word-sized entries, detrended score (exploratory)

Plaintext for controls: Pliny NH 20-27, 455954 letters. Detection: z(n) > 4.0.

### (a) Identical words at multiples of the disk count

| Text | Language layout | Disks | Entries per letter | Runs | z(true n) > 4 | Max z over n 3-15 (mean) | Best n (most common) |
|---|---|---:|---:|---:|---:|---:|---|
| Cylinder, disks in turn | A | 5 | 1 | 5 | 5/5 | 83.77 | 5 |
| Cylinder, disks in turn | A | 7 | 1 | 5 | 5/5 | 49.44 | 7 |
| Cylinder, disks in turn | A | 12 | 1 | 5 | 5/5 | 29.46 | 12 |
| Cylinder, disks in turn | A | 5 | 3 | 5 | 5/5 | 45.54 | 5 |
| Cylinder, disks in turn | A | 7 | 3 | 5 | 5/5 | 38.86 | 7 |
| Cylinder, disks in turn | A | 12 | 3 | 5 | 5/5 | 27.58 | 12 |
| Cylinder, disks reset each line | A | 5 | 1 | 5 | 5/5 | 5.93 | 5 |
| Cylinder, disks reset each line | A | 7 | 1 | 5 | 0/5 | 2.35 | 7 |
| Cylinder, disks reset each line | A | 12 | 1 | 5 | 0/5 | 1.57 | 10 |
| Cylinder, disks random disk | A | 7 | 1 | 20 | 0/20 (false alarms) | 1.74 | 8 |
| Voynich | A | ? | ? | 1 | - | 1.85 | 5 |
| Cylinder, disks in turn | B | 5 | 1 | 5 | 5/5 | 81.60 | 5 |
| Cylinder, disks in turn | B | 7 | 1 | 5 | 5/5 | 49.18 | 7 |
| Cylinder, disks in turn | B | 12 | 1 | 5 | 5/5 | 29.38 | 12 |
| Cylinder, disks in turn | B | 5 | 3 | 5 | 5/5 | 52.44 | 5 |
| Cylinder, disks in turn | B | 7 | 3 | 5 | 5/5 | 42.84 | 7 |
| Cylinder, disks in turn | B | 12 | 3 | 5 | 5/5 | 28.76 | 12 |
| Cylinder, disks reset each line | B | 5 | 1 | 5 | 5/5 | 5.52 | 5 |
| Cylinder, disks reset each line | B | 7 | 1 | 5 | 2/5 | 3.67 | 7 |
| Cylinder, disks reset each line | B | 12 | 1 | 5 | 0/5 | 2.22 | 11 |
| Cylinder, disks random disk | B | 7 | 1 | 20 | 1/20 (false alarms) | 1.57 | 8 |
| Voynich | B | ? | ? | 1 | - | 1.75 | 10 |

- Controls (positive detection 100% >= 90%; negative quiet 98% >= 90%): PASS
- Voynich -> refuted (exploratory: the T307 run printed the Voynich lag curve)
- Voynich A identical-word rate by lag (x1000): 1:8.8 2:9.6 3:9.7 4:9.9 5:10.9 6:9.7 7:8.4 8:8.4 9:8.9 10:8.8 11:9.8 12:9.1 13:7.4 14:8.8 15:7.6 16:7.8 17:8.4 18:7.4 19:8.3 20:6.8 21:8.0 22:7.3 23:7.6 24:8.3 25:9.3 26:7.8 27:7.8 28:7.2 29:7.9 30:8.7 31:8.1 32:6.5
- Voynich A z by disk count: 3:+0.53 4:-1.63 5:+1.85 6:+1.24 7:-0.57 8:-1.48 9:-0.48 10:-0.08 11:+0.60 12:+1.08 13:-1.00 14:-0.06 15:+0.35
- Voynich B identical-word rate by lag (x1000): 1:8.4 2:10.6 3:9.0 4:10.2 5:7.9 6:9.1 7:8.9 8:7.7 9:7.8 10:9.5 11:7.6 12:7.2 13:8.2 14:7.6 15:8.7 16:7.6 17:8.6 18:7.5 19:8.0 20:8.9 21:8.1 22:7.7 23:7.5 24:7.5 25:8.3 26:8.1 27:7.7 28:7.8 29:6.8 30:7.2 31:7.8 32:6.9
- Voynich B z by disk count: 3:-0.89 4:-0.58 5:+1.57 6:-1.26 7:+0.14 8:-1.78 9:-0.88 10:+1.75 11:-0.86 12:-1.32 13:+0.53 14:-0.30 15:+0.33
