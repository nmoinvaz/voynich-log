# T1329 recount, variant reviewed
options: {"minlines": 1, "style": "reviewed"}

## Controls
- C1 dp vs brute force: 400 invented paragraphs, 0 mismatches: pass
- C2 walk sampler frequencies: 25 paragraphs, worst deviation 2.57 SD (limit 5): pass
- C5 ZL3b walk-sampler mean 101.7897 vs exact 101.7772: z 0.35: pass
- C3 ZL3b pairs-only draws detected at p<.01: 0/20, pair tables kept True: pass
- C4 ZL3b planted target 128 (ceiling 131, wanted 128), excess 7.419 SD, detected 20/20 by exact p, strings valid True: pass
- C5 IT2a walk-sampler mean 99.6096 vs exact 99.6131: z -0.10: pass
- C3 IT2a pairs-only draws detected at p<.01: 0/20, pair tables kept True: pass
- C4 IT2a planted target 126 (ceiling 127, wanted 126), excess 7.648 SD, detected 20/20 by exact p, strings valid True: pass
- controls overall: pass

## Counts
| Reading | Paragraphs | Order can change | Triple can change | Observed triples | Exact mean | Exact SD | Exact p | Shuffle mean | Shuffle p | Obs quads | Quad shuffle mean | Quad shuffle SD | Quad shuffle p |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 712 | 147 | 45 | 101 | 101.7772 | 3.5346 | 0.641259 | 101.7897 | 0.644736 | 8 | 7.0156 | 1.3467 | 0.344466 |
| IT2a | 746 | 143 | 43 | 100 | 99.6131 | 3.4501 | 0.513329 | 99.6096 | 0.512549 | 8 | 6.3966 | 1.1807 | 0.173883 |

## Paragraph length (lines): count
- ZL3b: 1:1, 2:62, 3:157, 4:139, 5:96, 6:80, 7:44, 8:31, 9:22, 10:18, 11:11, 12:4, 13:12, 14:7, 15:6, 16:7, 17:1, 18:1, 19:1, 20:1, 21:2, 22:1, 23:1, 24:1, 25:2, 26:1, 29:1, 30:1, 32:1
- IT2a: 1:29, 2:69, 3:156, 4:140, 5:94, 6:86, 7:43, 8:35, 9:20, 10:17, 11:9, 12:4, 13:12, 14:4, 15:6, 16:6, 18:2, 19:3, 20:1, 21:3, 23:1, 25:2, 26:1, 29:1, 30:1, 32:1

## Opening class counts
- ZL3b: ch:139, d:620, f:34, k:101, o:545, other:101, p:378, q:528, s:414, sh:191, t:386, y:586 (lines 4023)
- IT2a: ch:131, d:617, f:36, k:104, o:543, other:104, p:382, q:528, s:411, sh:189, t:399, y:579 (lines 4023)
