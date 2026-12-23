# supported

T376's numbers reproduce. Both outputs of `scripts/t376_display_forms.py` are byte-identical to `results/t376`,
and every figure in F384 and F390 matches at its logged rounding.
One sentence of F390 about planted classes is too broad (see below). It is not a number and does not change the verdict.

## Findings figures

| Source | Figure | Logged | Replayed | Match |
|---|---|---|---|---|
| F384 | ZL p: n, written, t, k | 1061, 32, 54, 53 | 1061, 32, 54, 53 | yes |
| F384 | ZL f: n, written, k, t | 274, 14, 54, 49 | 274, 14, 54, 49 | yes |
| F384 | ZL cph: n, written, k, cth | 124, 45, 69, 67 | 124, 45, 69, 67 | yes |
| F384 | ZL cfh: n, written, cth, ckh | 44, 20, 75, 73 | 44, 20, 75, 73 | yes |
| F384 | IT2a p: written, best two | 33, 55, 55 | 33, 55, 55 | yes |
| F384 | IT2a f: written, best two | 13, 50, 48 | 13, 50, 48 | yes |
| F384 | planted control: K to c, next s | 72, 8 | 72, 8 | yes |
| F384 | no partner leads by .15 (ZL and IT2a, A+B) | none | none | yes |
| F390 | ZL p first: n, written, t, k | 1061, 32, 54, 53 | 1061, 32, 54, 53 | yes |
| F390 | ZL p body: n, written, t, k | 197, 49, 71, 67 | 197, 49, 71, 67 | yes |
| F390 | ZL f first: n, written, t, k | 274, 14, 49, 54 | 274, 14, 49, 54 | yes |
| F390 | ZL f body: n, written, t, k | 66, 27, 59, 59 | 66, 27, 59, 59 | yes |
| F390 | IT2a p first: written, t, k | 33, 55, 55 | 33, 55, 55 | yes |
| F390 | IT2a p body: written, t, k | 46, 69, 63 | 46, 69, 63 | yes |
| F390 | placebo positives for p | 1/98 | 1/98 | yes |

Body figures are in `replay/x376.txt` and `replay/x376_it.txt`. The placebo is in `replay/x376b.txt`.
The other 15 glyphs in the placebo gave 0/100.

## Every number in results/t376

### results/t376/t376_ZL3b-n.md

Cells are n / written / best / second / call.

| Row | Logged | Replayed | Match |
|---|---|---|---|
| Latin, c planted as K, K | 852 / 0% / c (72%) / s (8%) / c | 852 / 0% / c (72%) / s (8%) / c | yes |
| Voynich A+B, p | 1061 / 32% / t (54%) / k (53%) / — | 1061 / 32% / t (54%) / k (53%) / — | yes |
| Voynich A+B, f | 274 / 14% / k (54%) / t (49%) / — | 274 / 14% / k (54%) / t (49%) / — | yes |
| Voynich A+B, cph | 124 / 45% / k (69%) / cth (67%) / — | 124 / 45% / k (69%) / cth (67%) / — | yes |
| Voynich A+B, cfh | 44 / 20% / cth (75%) / ckh (73%) / — | 44 / 20% / cth (75%) / ckh (73%) / — | yes |
| Voynich A, p | 262 / 6% / t (50%) / k (50%) / — | 262 / 6% / t (50%) / k (50%) / — | yes |
| Voynich A, f | 83 / 4% / k (45%) / t (40%) / — | 83 / 4% / k (45%) / t (40%) / — | yes |
| Voynich A, cph | 68 / 41% / ckh (68%) / k (65%) / — | 68 / 41% / ckh (68%) / k (65%) / — | yes |
| Voynich A, cfh | 22 / 18% / t (68%) / cth (68%) / — | 22 / 18% / t (68%) / cth (68%) / — | yes |
| Voynich B, p | 799 / 33% / t (49%) / l (48%) / — | 799 / 33% / t (49%) / l (48%) / — | yes |
| Voynich B, f | 191 / 16% / k (49%) / t (45%) / — | 191 / 16% / k (49%) / t (45%) / — | yes |
| Voynich B, cph | 56 / 32% / cth (68%) / k (62%) / — | 56 / 32% / cth (68%) / k (62%) / — | yes |
| Voynich B, cfh | 22 / 5% / ckh (64%) / cth (59%) / — | 22 / 5% / ckh (64%) / cth (59%) / — | yes |

### results/t376/t376_IT2a-n.md

Cells are n / written / best / second / call.

| Row | Logged | Replayed | Match |
|---|---|---|---|
| Latin, c planted as K, K | 906 / 0% / c (75%) / s (8%) / c | 906 / 0% / c (75%) / s (8%) / c | yes |
| Voynich A+B, p | 1069 / 33% / t (55%) / k (55%) / — | 1069 / 33% / t (55%) / k (55%) / — | yes |
| Voynich A+B, f | 288 / 13% / k (50%) / t (48%) / — | 288 / 13% / k (50%) / t (48%) / — | yes |
| Voynich A+B, cph | 128 / 41% / k (67%) / ckh (66%) / — | 128 / 41% / k (67%) / ckh (66%) / — | yes |
| Voynich A+B, cfh | 47 / 19% / ckh (64%) / cth (62%) / — | 47 / 19% / ckh (64%) / cth (62%) / — | yes |
| Voynich A, p | 262 / 5% / t (52%) / k (50%) / — | 262 / 5% / t (52%) / k (50%) / — | yes |
| Voynich A, f | 90 / 3% / t (37%) / k (37%) / — | 90 / 3% / t (37%) / k (37%) / — | yes |
| Voynich A, cph | 71 / 37% / t (66%) / ckh (63%) / — | 71 / 37% / t (66%) / ckh (63%) / — | yes |
| Voynich A, cfh | 25 / 24% / ckh (60%) / ch (60%) / — | 25 / 24% / ckh (60%) / ch (60%) / — | yes |
| Voynich B, p | 807 / 34% / t (49%) / k (48%) / — | 807 / 34% / t (49%) / k (48%) / — | yes |
| Voynich B, f | 198 / 16% / k (48%) / t (43%) / — | 198 / 16% / k (48%) / t (43%) / — | yes |
| Voynich B, cph | 57 / 30% / cth (65%) / k (58%) / — | 57 / 30% / cth (65%) / k (58%) / — | yes |
| Voynich B, cfh | 22 / 0% / d (55%) / ckh (55%) / — | 22 / 0% / d (55%) / ckh (55%) / — | yes |

## Disagreements with the text

1. `findings.csv` F390 says "a planted class gives no single partner". The review scripts do not fully show that.
   - `replay/x376c.txt:5`: the planted class c|s is called as `s` (57%, next 19%, written 0%).
   - `replay/x376f.txt:5`: the planted class ct is called as `t` (61%, next 23%).
   - The classes ae, ei, ts and co give no call.
   - So the rule misses some two-letter classes and names one member for others. It never names the class itself.
2. F390 says swapping lifts body-line words "as much" as first-line ones, "and f likewise".
   This holds for p (+22 points both in ZL; +23 and +22 in IT2a, body and first).
   For ZL f the body lift with t or k is +32 points and the first-line lift is +35 (t) or +40 (k).

## Commands

The exact arguments are in `plan.md`. Each ran as
`nice -n 10 uv run -q --no-project --with numpy python -I -B`, Python 3.14.7, one process, 3000 s cap.
The two committed runs used cwd = the worktree. The copies used cwd = ~/Source/voynich-research.

| Command | Output in `replay/` | Exit |
|---|---|---:|
| `scripts/t376_display_forms.py` on ZL3b-n | `t376_ZL3b-n.md` | 0 |
| `scripts/t376_display_forms.py` on IT2a-n | `t376_IT2a-n.md` | 0 |
| `scripts/t1032_x376.py` | `x376.txt` | 0 |
| `scripts/t1032_x376_it.py` | `x376_it.txt` | 0 |
| `scripts/t1032_x376c.py` | `x376c.txt` | 0 |
| `scripts/t1032_x376f.py` | `x376f.txt` | 0 |
| `scripts/t1032_x376b.py` | `x376b.txt` | 0 |

`cmp results/t376/t376_<t>-n.md results/t1032/replay/t376_<t>-n.md` exited 0 for ZL3b and IT2a.

## Scripts added

- `scripts/t1032_pre.py` sets `sys.argv` for the imports.
- `scripts/t1032_x376{,b,c,f}.py` are the uncommitted review scripts with path changes only. `t1032_x376_it.py` reads IT2a.
- `make_readme.py` built the per-row tables from the two sets of files.

No old script was changed. No multiprocessing pool is involved.
F390's body, placebo and class figures had no committed script before this replay.

Input SHA-256:

- `voynich_20261028/data/ZL3b-n.txt` bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc
- `voynich_20261028/data/IT2a-n.txt` 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5
- `dl/bible/Latin.xml` 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31
