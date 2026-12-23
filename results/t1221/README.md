# T1221: recount of T582 (F672)

**Verdict: supported.** Every exact count and Jaccard value matches, and every draw-based value is
within tolerance, under the reviewed code's parse conventions. T582's "running-like" verdict
replays. Its running-text control is at the edge: it passes in only 27 of 40 fresh seed sets.

## Judged numbers

| Quantity | T582 | Recount |
|---|---:|---:|
| B pairs, across / within | 58 / 180 | 58 / 180 |
| B Jaccard, across / within | .1131 / .1192 | .1131 / .1192 |
| B drop (p) | +.0061 (.6342) | +.0061 (.6342) |
| A pairs, across / within | 13 / 48 | 13 / 48 |
| A drop (p) | -.0386 (.8716) | -.0386 (.8716) |
| Running arm (a), P5 to P95 | -.0086 to +.0179 | -.0086 to +.0179 |
| Chapter arm (b), P5 to P95 | +.0295 to +.0580 | +.0295 to +.0580 |
| Seeds with p < .05, (a) / (b) | 2/20, 20/20 | 2/20, 20/20 |
| Latin seed 0 pairs, (a) | 57 / 223 | 57 / 223 |
| Latin seed 0 pairs, (b) | 54 / 223 | 54 / 223 |

`checks.csv` has 91 rows, each with the file:line of T582's value. None fails: 65 exact, 23
draw-based, 3 stream checks. All 40 seeds in `arms.json` agree on pairs, drop and p.

## Independent draws

The judged run uses T582's seeds, so its draws are T582's draws. These are not:

| Value | T582 | 40 fresh sets of 20 seeds, mean (SD) | z |
|---|---:|---:|---:|
| (a) mean | +.0033 | +.0008 (.0020) | +1.22 |
| (a) P5 | -.0086 | -.0127 (.0038) | +1.08 |
| (a) P95 | +.0179 | +.0152 (.0041) | +0.67 |
| (b) mean | +.0447 | +.0449 (.0019) | -0.10 |
| (b) P5 | +.0295 | +.0334 (.0028) | -1.34 |
| (b) P95 | +.0580 | +.0581 (.0041) | -0.02 |

With 200,000 shuffles under another seed, B's p is .6369 and A's is .8801. `compare.txt` has the
rest.

B's drop lies inside (a)'s P5 to P95 in 40 of 40 fresh sets and inside (b)'s in 0 of 40.

## The running-text control

T582's rule wants p < .05 on at most 2 of 20 seeds of arm (a).

| Seeds with p < .05, of 20 | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| Fresh sets, of 40 | 6 | 13 | 8 | 11 | 2 |

13 of 40 sets would end "control-failed" and leave the Voynich unscored. Over the 800 layouts, 8.75%
reach p < .05, against a nominal 5%. The sets are not independent: all offsets come from the same
60,000 Latin words.

## Unstated steps

The judged reading is the reviewed code's. Each alternative is toggled alone (`unstated.csv`).
No alternative moves B's drop out of (a)'s range or into (b)'s. Four fail control (a).

| Judged reading | Read from | Alternative | B drop | (a) p < .05 | Verdict |
|---|---|---|---:|---:|---|
| as judged | | | +.0061 | 2/20 | running-like |
| pages f<n>r/v only, so fRos is dropped | `t130_133.zl_lines` | keep fRos | +.0061 | 3/20 | control-failed |
| a line with no kept word is dropped | `zl_lines` | keep it | +.0061 | 2/20 | running-like |
| `<~>` is removed, joining two words | `zl_lines` | split there | +.0055 | 1/20 | running-like |
| words are `[a-z]+` | `zl_lines` | keep every word | +.0062 | 0/20 | running-like |
| a comma splits words | `zl_lines` | delete the comma | +.0063 | 2/20 | running-like |
| `[a:b]` takes a | `zl_lines` | take b | +.0048 | 3/20 | control-failed |
| `@` starts a paragraph | `zl_lines` | it does not | +.0065 | 2/20 | running-like |
| across pairs stay on one page | `t582_vocab.pairs` | cross pages | +.0153 | 5/20 | control-failed |
| Latin words are letter runs | `t575_topic.raw_chapters` | split at spaces | +.0061 | 2/20 | running-like |
| k, y, z become c, i, s in Latin | `t575_topic.clean` | no merge | +.0061 | 2/20 | running-like |
| (a) draws from the first 60,000 words | `t575_topic.Ctx` | whole Bible | +.0061 | 4/20 | control-failed |
| each paragraph wraps at its own width | `scorecard.skeleton` | one width | +.0061 | 2/20 | running-like |
| (b) fills the longest paragraphs first | `t575_topic.stream_b` | layout order | +.0061 | 2/20 | running-like |
| percentiles interpolate linearly | `t575_topic.pct` | nearest rank | +.0061 | 2/20 | running-like |

The `<~>` mark is on six B lines, f34r.4 to f34r.9 (`ZL3b-n.txt:1416-1422`). T582 reads
`chckhy<~>oltchedy` at line 1416 as one word.

T582 reads the layout from `voynich-research`'s ZL3b and the page headers from `dl/`. The two files
are identical (sha256 `bf5b6d4a...`).

## How independent

- I recounted T575 earlier (T1165). My notes gave the blind pass T575's word filter, paragraph
  starts, `[a:b]` reading, comma split and Latin merge.
- The blind pass (`blind.txt`, commit d8686919) was pushed before I read any T582 script.
- T582's JSON files were opened only after the judged run was pushed.
- Neither T582's nor T575's scripts were imported or run.

| Blind pass | T582 | Blind |
|---|---:|---:|
| B pairs, across / within | 58 / 180 | 58 / 180 |
| B drop | +.0061 | +.0055 |
| A drop | -.0386 | -.0386 |
| Latin seed 0 pairs, (a) | 57 / 223 | 56 / 224 |
| Latin seed 0 pairs, (b) | 54 / 223 | 54 / 215 |
| Verdict | running-like | control-failed |

As a negative control, `t1221_compare.py` judges the blind conventions too: 16 of 88 rows fail.
The current `blind` stage reprints the same numbers as `blind.txt` under a changed header line.

## Text notes

- T582's section table leaves out A's pharmaceutical section (16 pages, 5 across and 0 within
  pairs). Its loop covers H, B, S, T and C only. No number moves.
- The issue names `results/t582/README.md`, which does not exist.

## Run

Python 3.10.0 standard library, one process, below-normal priority.

```
python3 -I -B scripts/t1221_recount.py {blind|judged|reps|toggles} DL OUT
python3 -I -B scripts/t1221_compare.py DL REPO results/t1221/run1 results/t1221
```

All stages exit 0. A second run of `judged`, `reps`, `toggles` and the compare is byte-identical.
