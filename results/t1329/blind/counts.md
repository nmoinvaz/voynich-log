# T1329 recount, variant blind
options: {"alt": "first", "lang": "AB", "minlines": 1, "unknown": "other"}

## Controls
- C1 dp vs brute force: 400 invented paragraphs, 0 mismatches: pass
- C2 walk sampler frequencies: 25 paragraphs, worst deviation 2.57 SD (limit 5): pass
- C5 ZL3b walk-sampler mean 103.0044 vs exact 102.9744: z 0.83: pass
- C3 ZL3b pairs-only draws detected at p<.01: 1/20, pair tables kept True: pass
- C4 ZL3b planted target 129 (ceiling 133, wanted 129), excess 7.182 SD, detected 20/20 by exact p, strings valid True: pass
- C5 IT2a walk-sampler mean 100.8825 vs exact 100.8533: z 0.82: pass
- C3 IT2a pairs-only draws detected at p<.01: 0/20, pair tables kept True: pass
- C4 IT2a planted target 127 (ceiling 130, wanted 127), excess 7.312 SD, detected 20/20 by exact p, strings valid True: pass
- controls overall: pass

## Counts
| Reading | Paragraphs | Order can change | Triple can change | Observed triples | Exact mean | Exact SD | Exact p | Shuffle mean | Shuffle p | Obs quads | Quad shuffle mean | Quad shuffle SD | Quad shuffle p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 713 | 146 | 47 | 101 | 102.9744 | 3.6235 | 0.752923 | 103.0044 | 0.757524 | 8 | 7.0646 | 1.3684 | 0.366863 |
| IT2a | 744 | 144 | 46 | 101 | 100.8533 | 3.5759 | 0.539626 | 100.8825 | 0.543646 | 8 | 6.7890 | 1.2785 | 0.276472 |

## Paragraph length (lines): count
- ZL3b: 2:64, 3:158, 4:139, 5:95, 6:80, 7:44, 8:31, 9:22, 10:17, 11:12, 12:4, 13:12, 14:7, 15:6, 16:7, 17:1, 18:1, 19:1, 20:1, 21:2, 22:1, 23:1, 24:1, 25:2, 26:1, 29:1, 30:1, 32:1
- IT2a: 1:28, 2:69, 3:155, 4:140, 5:94, 6:86, 7:43, 8:35, 9:20, 10:16, 11:9, 12:4, 13:12, 14:5, 15:6, 16:6, 18:2, 19:3, 20:1, 21:3, 23:1, 25:2, 26:1, 29:1, 30:1, 32:1

## Opening class counts
- ZL3b: ch:130, d:614, f:34, k:102, o:538, other:127, p:380, q:525, s:415, sh:186, t:390, y:584 (lines 4025)
- IT2a: ch:129, d:617, f:35, k:102, o:541, other:111, p:382, q:528, s:411, sh:187, t:400, y:580 (lines 4023)
