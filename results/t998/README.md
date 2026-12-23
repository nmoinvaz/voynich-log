# T998: replay of T375

**undecided** (by the rule in [plan.md](plan.md))

- Every number that a committed T375 script prints reproduces. All 8 logged reports and logs are byte-identical, and all
  69 numbers checked from F383, F388 and F391 match.
- It is not "supported" because F388's decisive partner shares (l 75%, iin 71%; IT2a 75/69) have no committed script.
- A new helper recomputes all of F388's shares, and they match. It does not decide.

## Files in results/t375

Numbers is the count of numeric tokens in the logged file.

| Logged | Replayed (`replay/`) | Numbers | Result |
|---|---|---:|---|
| `results/t375/t375_ZL3b-n.md` | `replay/t375_ZL3b-n.md` | 156 | identical |
| `results/t375/t375_ZL3b-n.corrected.md` | `replay/t375_ZL3b-n.corrected.md` | 162 | identical |
| `results/t375/t375_IT2a-n.md` | `replay/t375_IT2a-n.md` | 156 | identical |
| `results/t375/t375_IT2a-n.corrected.md` | `replay/t375_IT2a-n.corrected.md` | 162 | identical |
| `results/t375/zl.log` | `replay/ZL3b-n.first.log` | 156 | identical |
| `results/t375/it.log` | `replay/IT2a-n.first.log` | 156 | identical |
| `results/t375/ZL3b-n.fix.log` | `replay/ZL3b-n.fix.log` | 162 | identical |
| `results/t375/IT2a-n.fix.log` | `replay/IT2a-n.fix.log` | 162 | identical |

`fix_done.txt` logs exit 0 for both fix runs; the replay also exits 0 (`replay/exit.txt`).

## Findings rows against the replayed reports

`first` is the script before the review fix (686ca25c), `corrected` is the current one. Full list from `compare.txt`.

| Row | Reading | Script | Number | Logged | Replayed | Match |
|---|---|---|---|---:|---:|---|
| F383 | ZL3b-n | first | end m excess | +0.152 | +0.152 | yes |
| F383 | ZL3b-n | first | end r excess | -0.088 | -0.088 | yes |
| F383 | ZL3b-n | first | end l excess | -0.024 | -0.024 | yes |
| F383 | ZL3b-n | first | end o excess | -0.024 | -0.024 | yes |
| F383 | ZL3b-n | first | end m z | 36.2 | 36.2 | yes |
| F383 | ZL3b-n | first | end r z | -16.8 | -16.8 | yes |
| F383 | ZL3b-n | first | stem r excess | -0.054 | -0.054 | yes |
| F383 | ZL3b-n | first | stem o excess | -0.029 | -0.029 | yes |
| F383 | ZL3b-n | first | stem n excess | +0.035 | +0.035 | yes |
| F383 | ZL3b-n | first | stem y excess | +0.180 | +0.180 | yes |
| F383 | ZL3b-n | first | stem m excess | +0.007 | +0.007 | yes |
| F383 | ZL3b-n | first | stem r z | -5.8 | -5.8 | yes |
| F383 | ZL3b-n | first | stem y z | 2.7 | 2.7 | yes |
| F383 | ZL3b-n | first | stem m z | 2.6 | 2.6 | yes |
| F383 | ZL3b-n | first | vector r | +0.74 | +0.74 | yes |
| F383 | ZL3b-n | first | vector z | 4.2 | 4.2 | yes |
| F383 | IT2a-n | first | vector z | 4.8 | 4.8 | yes |
| F383 | ZL3b-n | first | undo words | 543 | 543 | yes |
| F383 | ZL3b-n | first | undo as written % | 56 | 56 | yes |
| F383 | ZL3b-n | first | undo after m->r % | 77 | 77 | yes |
| F383 | IT2a-n | first | undo words | 576 | 576 | yes |
| F383 | IT2a-n | first | undo as written % | 56 | 56 | yes |
| F383 | IT2a-n | first | undo after m->r % | 76 | 76 | yes |
| F383 | ZL3b-n | first | other partners % | 10 | 10 | yes |
| F383 | IT2a-n | first | other partners % | 11 | 11 | yes |
| F383 | ZL3b-n | first | start y excess | +0.121 | +0.121 | yes |
| F383 | ZL3b-n | first | start s excess | +0.093 | +0.093 | yes |
| F383 | ZL3b-n | first | start d excess | +0.058 | +0.058 | yes |
| F383 | ZL3b-n | first | start vector r | +0.72 | +0.72 | yes |
| F383 | ZL3b-n | first | start vector z | 3.7 | 3.7 | yes |
| F391 | ZL3b-n | corrected | end m excess | +0.142 | +0.142 | yes |
| F391 | ZL3b-n | corrected | end r excess | -0.118 | -0.118 | yes |
| F391 | ZL3b-n | corrected | end l excess | -0.049 | -0.049 | yes |
| F391 | ZL3b-n | corrected | end o excess | -0.021 | -0.021 | yes |
| F391 | ZL3b-n | corrected | end y excess | +0.018 | +0.018 | yes |
| F391 | ZL3b-n | corrected | end g excess | +0.016 | +0.016 | yes |
| F391 | ZL3b-n | corrected | end d excess | +0.011 | +0.011 | yes |
| F391 | ZL3b-n | corrected | end n excess | +0.011 | +0.011 | yes |
| F391 | ZL3b-n | corrected | end m z | 36.2 | 36.2 | yes |
| F391 | ZL3b-n | corrected | end r z | -16.8 | -16.8 | yes |
| F391 | ZL3b-n | corrected | end l z | -7.6 | -7.6 | yes |
| F391 | ZL3b-n | corrected | end o z | -6.7 | -6.7 | yes |
| F391 | ZL3b-n | corrected | end y z | 3.9 | 3.9 | yes |
| F391 | ZL3b-n | corrected | end g z | 11.2 | 11.2 | yes |
| F391 | ZL3b-n | corrected | end d z | 5.2 | 5.2 | yes |
| F391 | ZL3b-n | corrected | end n z | 4.0 | 4.0 | yes |
| F391 | ZL3b-n | corrected | stem m excess | +0.015 | +0.015 | yes |
| F391 | ZL3b-n | corrected | stem r excess | -0.068 | -0.068 | yes |
| F391 | ZL3b-n | corrected | stem d excess | +0.036 | +0.036 | yes |
| F391 | ZL3b-n | corrected | stem y excess | +0.031 | +0.031 | yes |
| F391 | ZL3b-n | corrected | stem n excess | +0.016 | +0.016 | yes |
| F391 | ZL3b-n | corrected | stem m z | 2.6 | 2.6 | yes |
| F391 | ZL3b-n | corrected | stem r z | -5.8 | -5.8 | yes |
| F391 | ZL3b-n | corrected | stem d z | 7.2 | 7.2 | yes |
| F391 | ZL3b-n | corrected | stem y z | 2.7 | 2.7 | yes |
| F391 | IT2a-n | corrected | end m excess | +0.152 | +0.152 | yes |
| F391 | IT2a-n | corrected | end m z | 33.9 | 33.9 | yes |
| F391 | IT2a-n | corrected | stem m z | 3.1 | 3.1 | yes |
| F391 | ZL3b-n | corrected | undo as written % | 56 | 56 | yes |
| F391 | ZL3b-n | corrected | undo m->r % | 77 | 77 | yes |
| F391 | ZL3b-n | corrected | best other partner % | 76 | 76 | yes |
| F391 | ZL3b-n | corrected | non-form glyphs to r % | 25 | 25 | yes |
| F391 | ZL3b-n | first | uncentered y excess | +0.148 | +0.148 | yes |
| F388 | ZL3b-n | first | end m excess | +0.152 | +0.152 | yes |
| F388 | ZL3b-n | first | end r excess | -0.088 | -0.088 | yes |
| F388 | ZL3b-n | first | end l excess | -0.024 | -0.024 | yes |
| F388 | ZL3b-n | first | end o excess | -0.024 | -0.024 | yes |
| F388 | ZL3b-n | first | end n excess | +0.033 | +0.033 | yes |
| F388 | ZL3b-n | first | end n z | 4.0 | 4.0 | yes |

## F388 shares, recomputed beside (does not decide)

`t998_f388.py`, all line-final m words with paragraph ends included (population b, `f388.txt`). Counts for ZL3b-n A+B are
337, 469, 455 and 434 of 607; for IT2a-n 362, 497, 486 and 451 of 649.

| F388 figure | Logged | Replayed |
|---|---|---|
| ZL words; as written, r, l, iin, in, n, s, y (%) | 607; 56, 77, 75, 71, 63, 42, 39, 13 | 607; 55.5, 77.3, 75.0, 71.5, 63.1, 41.7, 39.0, 13.2 |
| IT2a l, iin, r (%) | 75, 69, 77 | 74.9, 69.5, 76.6 |
| ZL A: r, l, iin (%) | 72, 69, 64 | 71.8, 68.8, 64.1 |
| ZL B: r, l, iin (%) | 75, 73, 70 | 75.3, 73.2, 70.5 |
| First-line p, 1,061: t, k, ke, te (%) | 54, 53, 31, 19 | 54.4, 52.9, 30.8, 18.6 |
| First-line f, 274: k, t, ke, te (%) | 54, 49, 27, 12 | 54.4, 49.3, 27.0, 12.0 |

Exact values round to the logged ones (71.499 to 71, 69.49 to 69).

## Not produced by any committed T375 script

- F383, F391 and tasks.csv: the controls (plain Latin, rep z -1.1; planted M, paired +.82, rep z 6.5, undo 40% to 87%).
  Not rerun.
- F388: everything except r 77% and 56% as written. The deficits it quotes come from the first script and match.

## What disagrees with the text

- No number differs.
- F388 cites `scripts/t375_final_forms.py` as its evidence, but that script does not print F388's partner or p/f shares.
- F388 counts 607 words with paragraph ends included. The script leaves them out (543 words), where l is 76.1% and iin
  72.6% against the logged 75% and 71%.

## Commands

From the worktree root. Python is `nice -n 10 uv run -q --no-project --with numpy python -I -B`; one process at a time.

| Command | Exit |
|---|---:|
| `sh scripts/t998_run.sh` (four T375 runs, 500 draws, seed 375) | 0, each run 0 |
| `python3 -I -B scripts/t998_compare.py > results/t998/compare.txt` | 0 |
| `py scripts/t998_f388.py ~/Source/voynich-research x x ~/Source/voynich-log/dl > results/t998/f388.txt` | 0 |

Two earlier tries of the helper exited 1 (`vx` reads four arguments at import). A first pass of the compare script
reported two false mismatches from a key clash (vector r against glyph `r`). Both were bugs in the new scripts.

Copied script: `scripts/t998_t375_final_forms_686ca25c.py`, extracted unchanged from git. Nothing was patched.
