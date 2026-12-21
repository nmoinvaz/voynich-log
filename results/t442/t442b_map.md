## T442b: EVA tables for v101, FSG and Currier, word agreement and which side

Tables learned by EM alignment against ZL, IT2a and both pooled (method in the docstring). A unit maps to '?' unless seen >= 10 times with one EVA string holding >= .5 of its count. Agreement uses the table learned on the other reference.

### Word agreement

| Pair | Word identity, same-count lines (tokens) | Aligned word share, all common lines |
|---|---|---:|
| ZL vs IT2a | 0.924 (23,872) | 0.876 |
| GC (IT2a table) vs ZL | 0.918 (19,719) | 0.841 |
| GC (ZL table) vs IT2a | 0.914 (18,299) | 0.828 |
| FG (IT2a table) vs ZL | 0.842 (19,258) | 0.782 |
| FG (ZL table) vs IT2a | 0.867 (23,153) | 0.821 |
| CD (IT2a table) vs ZL | 0.897 (10,206) | 0.830 |
| CD (ZL table) vs IT2a | 0.884 (10,779) | 0.825 |

### Which side, where ZL and IT2a differ (same token count in all three)

| File | Table | Positions | Equals ZL | Equals IT2a | Neither |
|---|---|---:|---:|---:|---:|
| GC | pooled | 1,038 | 0.418 | 0.368 | 0.214 |
| GC | ZL | 1,038 | 0.434 | 0.372 | 0.194 |
| GC | IT2a | 1,038 | 0.419 | 0.370 | 0.211 |
| FG | pooled | 1,154 | 0.270 | 0.510 | 0.219 |
| FG | ZL | 1,154 | 0.270 | 0.510 | 0.219 |
| FG | IT2a | 1,154 | 0.270 | 0.510 | 0.219 |
| CD | pooled | 524 | 0.502 | 0.256 | 0.242 |
| CD | ZL | 524 | 0.502 | 0.254 | 0.244 |
| CD | IT2a | 524 | 0.487 | 0.254 | 0.260 |

### GC (GC2a-n.txt): 54 units mapped, 53 of them the same in all three tables; tokens made unreadable 685 of 36,663 (0.019)

| Unit | Count (pooled, expected) | EVA (pooled) | Share | Mapped | ZL table | IT2a table | Next strings (pooled) |
|---|---:|---|---:|---|---|---|---|
| `o` | 9,611 | o | 0.98 | yes | o | o | a 0.01, (empty) 0.01 |
| `9` | 6,814 | y | 0.99 | yes | y | y | (empty) 0.00, o 0.00 |
| `a` | 5,253 | a | 0.97 | yes | a | a | o 0.02, (empty) 0.01 |
| `c` | 5,081 | e | 0.97 | yes | e | e | (empty) 0.02, ch 0.00 |
| `1` | 4,514 | ch | 0.98 | yes | ch | ch | ee 0.00, (empty) 0.00 |
| `8` | 4,158 | d | 0.99 | yes | d | d | (empty) 0.00, dy 0.00 |
| `e` | 4,104 | l | 0.98 | yes | l | l | (empty) 0.01, r 0.00 |
| `h` | 3,892 | k | 0.98 | yes | k | k | (empty) 0.01, t 0.01 |
| `y` | 2,446 | r | 0.97 | yes | r | r | s 0.02, (empty) 0.00 |
| `k` | 2,327 | t | 0.97 | yes | t | t | k 0.02, (empty) 0.01 |
| `4` | 2,292 | q | 0.99 | yes | q | q | (empty) 0.01, y 0.00 |
| `m` | 1,623 | iin | 0.98 | yes | iin | iin | ain 0.01, in 0.00 |
| `2` | 1,420 | sh | 0.97 | yes | sh | sh | ch 0.02, (empty) 0.00 |
| `7` | 1,041 | d | 0.99 | yes | d | d | e 0.00, ed 0.00 |
| `C` | 1,007 | ee | 0.97 | yes | ee | ee | ch 0.01, (empty) 0.01 |
| `s` | 904 | s | 0.94 | yes | s | s | r 0.05, e 0.00 |
| `n` | 680 | in | 0.94 | yes | in | in | iin 0.03, (empty) 0.01 |
| `K` | 425 | cth | 0.97 | yes | cth | cth | ckh 0.02, ith 0.01 |
| `H` | 391 | ckh | 0.95 | yes | ckh | ckh | cth 0.01, (empty) 0.01 |
| `p` | 368 | m | 0.98 | yes | m | m | d 0.01, r 0.01 |
| `g` | 362 | p | 0.98 | yes | p | p | f 0.01, po 0.00 |
| `j` | 246 | p | 0.99 | yes | p | p | fy 0.00, k 0.00 |
| `A` | 239 | o | 0.66 | yes | o | o | a 0.24, y 0.08 |
| `3` | 215 | sh | 0.96 | yes | sh | sh | dsh 0.01, (empty) 0.01 |
| `5` | 164 | sh | 0.93 | yes | sh | sh | cs 0.04, she 0.01 |
| `z` | 161 | ir | 0.93 | yes | ir | ir | is 0.04, in 0.01 |
| `(` | 122 | y | 0.94 | yes | y | y | q 0.02, (empty) 0.01 |
| `d` | 106 | eee | 0.87 | yes | eee | eee | che 0.05, iee 0.02 |
| `f` | 85 | f | 0.88 | yes | f | f | p 0.11, fch 0.01 |
| `i` | 83 | i | 0.89 | yes | i | i | (empty) 0.05, e 0.02 |
| `M` | 70 | iiin | 0.84 | yes | iiin | iiin | iin 0.11, eiin 0.03 |
| `%` | 59 | sh | 1.00 | yes | sh | sh | she 0.00, s 0.00 |
| `I` | 53 | ii | 0.89 | yes | ii | ii | ai 0.06, a 0.04 |
| `u` | 52 | f | 0.94 | yes | f | f | p 0.04, (empty) 0.02 |
| `+` | 50 | sh | 0.98 | yes | sh | sh | l 0.02, (empty) 0.00 |
| `Z` | 49 | iir | 0.84 | yes | iir | iir | air 0.04, ir 0.02 |
| `J` | 48 | cph | 0.90 | yes | cph | cph | iph 0.04, cfh 0.04 |
| `6` | 44 | d | 0.95 | yes | d | d | ed 0.05, eed 0.00 |
| `N` | 42 | n | 0.98 | yes | n | n | r 0.02, an 0.00 |
| `*` | 41 | g | 0.46 | no | g | ? | m 0.46, d 0.07 |
| `G` | 40 | cph | 0.95 | yes | cph | cph | cfh 0.03, cphh 0.02 |
| `x` | 37 | r | 1.00 | yes | r | r | hor 0.00, or 0.00 |
| `W` | 26 | k | 1.00 | yes | k | k | ko 0.00, ka 0.00 |
| `!` | 24 | sh | 0.96 | yes | sh | sh | ch 0.04, che 0.00 |
| `E` | 21 | c | 0.86 | yes | c | c | e 0.05, a 0.05 |
| `L` | 20 | cthh | 0.70 | yes | cthh | cthh | cthe 0.25, ctch 0.05 |
| `F` | 20 | cfh | 0.90 | yes | cfh | cfh | cph 0.10, cphe 0.00 |
| `t` | 17 | s | 0.94 | yes | s | s | r 0.06, or 0.00 |
| `P` | 16 | im | 0.94 | yes | im | im | (empty) 0.06, saim 0.00 |
| `U` | 14 | cfh | 0.86 | yes | cfh | cfh | ckh 0.07, cph 0.07 |
| `Y` | 14 | r | 0.93 | yes | r | r | ir 0.07, iir 0.00 |
| `l` | 13 | ckhh | 0.69 | yes | ckhh | ckhh | ckhe 0.15, ckhc 0.08 |
| `S` | 12 | es | 0.92 | yes | ? | es | er 0.08, ees 0.00 |
| `Q` | 12 | m | 0.92 | yes | m | m | ch 0.08, che 0.00 |
| `V` | 10 | ith | 0.60 | yes | ith | ith | ikh 0.30, ckh 0.10 |
| `&` | 9 | d | 1.00 | no | d | d | da 0.00, od 0.00 |
| `#` | 9 | sh | 1.00 | no | sh | sh | she 0.00, sho 0.00 |
| `$` | 8 | s | 0.75 | no | ? | ? | (empty) 0.13, a 0.12 |
| `b` | 8 | r | 0.88 | no | ? | ? | s 0.12, sd 0.00 |
| `R` | 7 | cphh | 0.86 | no | ? | ? | tee 0.14, teey 0.00 |
| `T` | 6 | s | 1.00 | no | ? | s | sa 0.00, sy 0.00 |
| `D` | 6 | een | 0.34 | no | ? | ? | ees 0.17, an 0.17 |
| `q` | 5 | iiil | 0.40 | no | ? | ? | iim 0.40, im 0.20 |
| `v` | 5 | ckh | 0.80 | no | ? | ? | ck 0.20, ckhe 0.00 |
| `\` | 5 | x | 0.80 | no | ? | ? | l 0.20, la 0.00 |
| `B` | 4 | eeeb | 0.75 | no | ? | ? | eeen 0.25, eeb 0.00 |
| `w` | 4 | f | 1.00 | no | ? | ? | fa 0.00, lf 0.00 |
| `X` | 3 | r | 1.00 | no | ? | ? | or 0.00, rch 0.00 |
| `r` | 3 | cfhe | 0.33 | no | ? | ? | cfhh 0.33, ifhh 0.33 |
| `|` | 1 | x | 1.00 | no | ? | ? | l 0.00, ol 0.00 |

FSG 'Z' after D/H/P/F: 2179 of 2179 (others: {'H': 957, 'D': 930, 'P': 219, 'F': 73}).

### FG (FG2a-n.txt): 24 units mapped, 24 of them the same in all three tables; tokens made unreadable 254 of 33,233 (0.008)

| Unit | Count (pooled, expected) | EVA (pooled) | Share | Mapped | ZL table | IT2a table | Next strings (pooled) |
|---|---:|---|---:|---|---|---|---|
| `O` | 9,820 | o | 0.98 | yes | o | o | (empty) 0.01, a 0.00 |
| `C` | 7,812 | e | 0.96 | yes | e | e | (empty) 0.02, ee 0.01 |
| `G` | 7,104 | y | 0.98 | yes | y | y | (empty) 0.01, o 0.00 |
| `A` | 5,579 | a | 0.93 | yes | a | a | o 0.04, (empty) 0.01 |
| `8` | 5,360 | d | 0.98 | yes | d | d | (empty) 0.01, dy 0.00 |
| `T` | 4,478 | ch | 0.96 | yes | ch | ch | (empty) 0.01, ee 0.01 |
| `D` | 4,009 | k | 0.97 | yes | k | k | (empty) 0.01, t 0.00 |
| `E` | 3,986 | l | 0.97 | yes | l | l | (empty) 0.01, r 0.00 |
| `R` | 2,833 | r | 0.95 | yes | r | r | s 0.02, (empty) 0.01 |
| `4` | 2,498 | q | 0.98 | yes | q | q | (empty) 0.01, y 0.00 |
| `M` | 2,339 | iin | 0.74 | yes | iin | iin | in 0.22, iiin 0.02 |
| `H` | 2,265 | t | 0.96 | yes | t | t | k 0.02, (empty) 0.01 |
| `S` | 1,950 | sh | 0.95 | yes | sh | sh | she 0.01, ch 0.01 |
| `2` | 918 | s | 0.94 | yes | s | s | r 0.03, (empty) 0.02 |
| `P` | 510 | p | 0.98 | yes | p | p | f 0.01, (empty) 0.01 |
| `HZ` | 459 | cth | 0.92 | yes | cth | cth | ct 0.02, ith 0.02 |
| `DZ` | 438 | ckh | 0.86 | yes | ckh | ckh | ek 0.02, ikh 0.02 |
| `K` | 434 | m | 0.90 | yes | m | m | g 0.07, d 0.01 |
| `I` | 415 | i | 0.91 | yes | i | i | (empty) 0.04, ii 0.03 |
| `N` | 246 | in | 0.88 | yes | in | in | ii 0.10, ir 0.01 |
| `F` | 123 | f | 0.86 | yes | f | f | l 0.06, (empty) 0.03 |
| `PZ` | 102 | cph | 0.84 | yes | cph | cph | iph 0.03, cfh 0.02 |
| `L` | 53 | n | 0.87 | yes | n | n | r 0.04, o 0.02 |
| `FZ` | 34 | cfh | 0.76 | yes | cfh | cfh | ifhh 0.09, efch 0.06 |
| `Y` | 9 | x | 0.89 | no | ? | ? | par 0.08, r 0.03 |

### CD (CD2a-n.txt): 32 units mapped, 29 of them the same in all three tables; tokens made unreadable 165 of 16,237 (0.010)

| Unit | Count (pooled, expected) | EVA (pooled) | Share | Mapped | ZL table | IT2a table | Next strings (pooled) |
|---|---:|---|---:|---|---|---|---|
| `O` | 9,738 | o | 0.97 | yes | o | o | a 0.01, (empty) 0.00 |
| `9` | 7,368 | y | 0.99 | yes | y | y | (empty) 0.01, a 0.00 |
| `C` | 6,515 | e | 0.96 | yes | e | e | (empty) 0.02, ch 0.01 |
| `8` | 5,509 | d | 0.98 | yes | d | d | (empty) 0.01, o 0.00 |
| `A` | 4,657 | a | 0.95 | yes | a | a | o 0.02, (empty) 0.01 |
| `S` | 4,632 | ch | 0.97 | yes | ch | ch | sh 0.01, (empty) 0.01 |
| `E` | 3,950 | l | 0.98 | yes | l | l | (empty) 0.01, ol 0.00 |
| `F` | 3,768 | k | 0.97 | yes | k | k | t 0.01, (empty) 0.01 |
| `R` | 2,429 | r | 0.95 | yes | r | r | s 0.03, (empty) 0.00 |
| `4` | 2,416 | q | 0.99 | yes | q | q | (empty) 0.01, y 0.00 |
| `P` | 2,207 | t | 0.97 | yes | t | t | k 0.02, (empty) 0.01 |
| `Z` | 2,057 | sh | 0.96 | yes | sh | sh | s 0.01, (empty) 0.01 |
| `M` | 1,658 | iin | 0.98 | yes | iin | iin | in 0.01, ain 0.00 |
| `2` | 888 | s | 0.94 | yes | s | s | r 0.04, (empty) 0.01 |
| `N` | 691 | in | 0.95 | yes | in | in | iin 0.02, ir 0.01 |
| `Q` | 596 | cth | 0.95 | yes | cth | cth | ct 0.02, ith 0.01 |
| `B` | 433 | p | 0.93 | yes | p | p | f 0.02, (empty) 0.01 |
| `X` | 412 | ckh | 0.93 | yes | ckh | ckh | ikh 0.02, cth 0.01 |
| `J` | 333 | m | 0.94 | yes | m | m | g 0.03, q 0.01 |
| `V` | 131 | f | 0.92 | yes | f | f | (empty) 0.03, p 0.02 |
| `T` | 118 | ir | 0.81 | yes | ir | ir | is 0.08, ar 0.03 |
| `W` | 114 | cph | 0.92 | yes | cph | cph | iiin 0.03, cth 0.02 |
| `D` | 101 | n | 0.78 | yes | n | n | r 0.13, o 0.08 |
| `3` | 69 | iiin | 0.54 | yes | iiin | iiin | o 0.16, iin 0.09 |
| `U` | 55 | iir | 0.67 | yes | iir | iir | o 0.11, ar 0.07 |
| `I` | 54 | i | 0.89 | yes | i | i | ee 0.04, (empty) 0.04 |
| `6` | 42 | g | 0.67 | yes | g | ? | m 0.24, ch 0.02 |
| `Y` | 30 | cfh | 0.93 | yes | cfh | cfh | sh 0.03, cphh 0.03 |
| `7` | 17 | d | 0.59 | yes | d | d | m 0.35, (empty) 0.06 |
| `K` | 16 | im | 0.94 | yes | im | im | ig 0.06, m 0.00 |
| `G` | 14 | il | 0.57 | yes | ? | ? | o 0.14, s 0.07 |
| `L` | 10 | iim | 0.60 | yes | ? | ? | am 0.20, o 0.10 |
| `H` | 8 | iil | 0.75 | no | ? | ? | al 0.12, ain 0.12 |
| `0` | 2 | o | 1.00 | no | ? | ? | os 0.00, so 0.00 |
| `5` | 1 | iiim | 1.00 | no | ? | ? | iim 0.00, (empty) 0.00 |

