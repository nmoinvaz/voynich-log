# T1570: recount of T101 and T102

**Verdict: supported.** All 120 deciding rows in checks.csv match, and so do the 7 others. T101 stays
refuted (compare8 3/8 and 2/8, R 1.52 and 1.45). T102 stays refuted (interval near-variant excess
+0.13% and -0.12%, against the Voynich's +2.76% and +3.14%).

Under the reviewed code's conventions and seeds every value, draw-based ones included, agrees at the
printed precision. The 128 values in results/compare8_cache.json are reproduced too (cache.txt).

| Chant coding | compare8 | Two-way | Top-5 | R | Near-variant excess |
|---|---:|---:|---:|---:|---:|
| word, pitch | 3/8 | 88% | 72% | 0.50 | +0.19% |
| word, interval | 3/8 | 87% | 96% | 1.52 | +0.13% |
| neume, pitch | 2/8 | 82% | 73% | 0.49 | -0.57% |
| neume, interval | 2/8 | 60% | 96% | 1.45 | -0.12% |

## Blind pass

blind.csv was committed (5cdff48d) before any reviewed script was opened. compare8's eight measures
are only named in the reports, not defined, so its definitions were guesses.

| Blind value | word pitch | word interval | neume pitch | neume interval |
|---|---:|---:|---:|---:|
| score | 4/8 | 2/8 | 1/8 | 2/8 |
| two-way | 100% | 99% | 99% | 83% |
| R | 0.48 | 1.48 | 0.49 | 1.42 |
| near-variant excess | +0.15% | +0.20% | -0.55% | -0.41% |

Both gates already came out the same way. The scores and two-way shares did not match until the
code's definitions were used (unstated.csv).

## Loader

The Voynich rows use the brace-deleting loader. compare8's committed loader still deletes braces.
scripts/vx.py now keeps the braced letters. Under it the near-variant excess is +2.76% (A) and
+3.15% (B), so the call does not move.

## Commands

All from the worktree root, one process at nice 10. Each exited 0.

```
python3.14 -I -B scripts/t1570_recount.py                               # blind.csv, run twice, identical
env PYTHONHASHSEED=K python3.14 -B -s scripts/t1570_final.py <scratch>  # K = 0, 4, 1: identical files
python3.14 -I -B scripts/t1570_cache.py results/t1570/values.csv        # cache.txt
python3.14 -B -s scripts/t1570_effects.py                               # effects.txt, exploratory
```

No value was found to depend on set order. The final script was given an import guard after its first
two runs; the third run's files are identical. Inputs: dl/cantus, dl/ivtff/ZL3b-n.txt, dl/bible, and
the Timm text from the research checkout (voynich_phase6/data).

## Seen before the blind pass

The first 600 bytes of results/mx_chants.json were printed (two chant records). They were not used.
t1570_explore.py counted chants per source looking for the stated 1,659 and found no exact filter.

## Text and code notes

None changes the verdict.

1. findings.csv:100 (F099) and tasks.csv:103 (T102) say interval coding makes transposed repeats
   exact. Each unit's first step is taken from the previous unit's last note (scripts/mx.py
   chant_text), so a transposed figure is exact only after its first symbol.
2. Same rows: T054's measure never counts an identical unit (scripts/t054_selfcite.py, ed1). A repeat
   that interval coding did make exact would not raise the excess.
3. scripts/mx.py:129: "until about `words` sung words" counts runs of 3 or more hyphens. The 30,000
   runs give 27,778 word units.
4. results/t101_104.md does not say that the compare8 columns use the first 20,000 units while R and
   the near-variant excess use all of them.

The effects in effects.txt are exploratory, one change at a time.
