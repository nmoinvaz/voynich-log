## T383a follow-ups, exploratory (voynich_20261028/data/IT2a-n.txt)

Decided after seeing T383a. Same statistic and null as T383a.

### 1. Clean positive control: marks shuffled within (frame, page), then line-final plume planted

| Seed | pos z | O/E line-last |
|---:|---:|---:|
| 0 (shuffled only) | -0.0 | 0.94 |
| 0 (shuffled + plant) | 0.3 | 1.05 |
| 1 (shuffled only) | -0.1 | 1.01 |
| 1 (shuffled + plant) | 1.8 | 1.10 |
| 2 (shuffled only) | -1.1 | 1.04 |
| 2 (shuffled + plant) | 0.6 | 1.13 |

### 2. Plume by the next word's first glyph

| Next first glyph | Plume slots | O/E sh | count z |
|---|---:|---:|---:|
| `q` | 2385 | 1.11 | +9.1 |
| `o` | 1716 | 1.01 | +0.3 |
| `ch` | 1380 | 0.89 | -4.4 |
| `d` | 914 | 0.93 | -2.2 |
| `sh` | 676 | 1.10 | +4.0 |
| `l` | 490 | 0.75 | -5.8 |
| `k` | 486 | 1.01 | +0.4 |
| `t` | 271 | 0.94 | -1.3 |
| `y` | 263 | 1.02 | +0.5 |
| `s` | 258 | 0.93 | -1.1 |
| `a` | 240 | 0.92 | -1.5 |
| `cth` | 198 | 0.87 | -2.0 |
| `r` | 152 | 0.59 | -3.7 |

next z, all: 7.2; next words starting with a bench glyph left out: 7.1 (7340 slots)

### 3. Priming by distance between the two words

| Class | Prior word | Slots | prime z | O/E after a marked slot |
|---|---|---:|---:|---:|
| plume | any | 10189 | 6.5 | 1.09 |
| plume | near (edit <= 2) | 3845 | 4.4 | 1.10 |
| plume | far (edit >= 3) | 6344 | 3.0 | 1.08 |
| loop | any | 10955 | 6.2 | 1.09 |
| loop | near (edit <= 2) | 3008 | 3.1 | 1.10 |
| loop | far (edit >= 3) | 7947 | 5.3 | 1.09 |
