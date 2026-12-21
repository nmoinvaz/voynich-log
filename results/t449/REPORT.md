# T449: formula-book Latin written by copying

Verdict: **undecided** (rule fixed before scoring: `results/t449/plan.md`). Not refuted, not favored.
Pliny 20-27 decides. Apicius gives the same verdict. Nothing committed or pushed.

## What was tested
Heavy-abbreviated Pliny 20-27 (78,573 words), with Apicius 1-5 (7,528 words) as the second text. Each word is, with
probability p, replaced by a one-sign variant (substitute, insert or delete one sign) of a word among the last k emitted
words. The stream is poured into the Voynich A and B layouts and scored on T448's 12 traits.
Grid: p in {.20, .35, .50} x k in {2, 5, 10}. Five copy seeds per point. A trait counts as matched when it matches in 3 of 5 seeds.
The best point was chosen on A only. B was scored only for chosen points, plus p=0 baselines.

## Rule
- Favored: on B the chosen point misses fewer than Timm (<4) and fewer than T448 heavy Pliny (<8).
- Refuted: no grid point moves >= 2 traits on A against T448 heavy Pliny (traits it misses that the point matches).

## Controls (all pass, `controls.md`)
| Control | Result |
|---|---|
| C1 copy at p=0 leaves the stream unchanged | pass |
| C2 whole-Pliny heavy at p=0 reproduces T448 heavy Pliny, A and B | pass (exact; drift rho within .002) |
| C3 reference misses recompute: heavy Pliny 8/8, Timm 7/4 | pass |
| C4 copying raises near-repeats and one-edit share (A, p=.5, k=2) | pass: -8% to +674%; 72% to 95% |

## Results (misses of 12; B per-seed range in brackets)
| Row | A | B |
|---|---:|---:|
| Timm (T448) | 7 | 4 |
| T448 heavy Pliny (whole text) | 8 | 8 |
| Pliny 20-27 heavy, p=0 | 9 | 7 |
| Pliny 20-27 plain, p=0 | 9 | 9 |
| **Pliny heavy + copy, chosen p=.20, k=2** | **7** | **8 (7-9)** |
| Pliny plain + copy, own best A point p=.20, k=5 | 8 | 10 (8-10) |
| Pliny plain + copy, at the heavy point | 9 | 10 (9-10) |
| Apicius heavy + copy, chosen p=.35, k=2 | 7 | 8 (7-8) |
| Apicius plain + copy, own best p=.50, k=2 | 7 | 8 (7-8) |

- Refutation test: the chosen Pliny point moves 3 traits on A (R, R_last, one-edit) and breaks 2 (drift, edge). The best
  grid point moves 4. Not refuted.
- Favored test: B misses 8, not below 8 and not below 4. Not favored.
- Copying alone (plain Pliny) does worse than abbreviation + copy on B (10 vs 8). Abbreviation does add something for Pliny.
  For Apicius the two tie at the own-best points (8 vs 8) and plain is worse at the heavy point (9 vs 8), so the answer is mixed.
- Copy overshoots the target. At p=.20 near-repeat excess is +440% on B (Voynich +29%). The one-edit share reaches 86% (Voynich
  99.7%). Types per 10k tokens (about 5,000 vs 2,300), end lock (.45 vs .81), line reset and edge MI stay far off.
- On the whole, copying moves one-edit and R_last, but breaks vocabulary drift and edge MI on A, and it does not touch the end lock, the line reset or types.
- Within the plan, p=0 on books 20-27 already misses 7 on B, beside 8 for T448's whole-text Pliny. That one trait is a text effect,
  not a copy effect. On B, copying (8) is no better than p=0 (7).

## Exploratory (labeled; chosen after seeing results; `explore_B.md`, `explore_lowp.md`)
- Full B grid: Pliny heavy 8-10 misses everywhere; Apicius heavy 7-8. No cell below 7.
- Low p (.03-.10, Pliny heavy): B 6 misses (one cell 5 in a single seed), A 7-8. Near-repeat excess falls to +19% to +72% at p=.03.
  Still above Timm's 4 on B. Misses left on B: edge, R, reset, near, types, MF.

## Caveats
- One abbreviation scheme (mine, from T448), one copy rule (uniform edit, copies cross line ends), single text.
- Apicius is small; its B layout overlaps A and is not disjoint text.
- Heavy p=0 on books 20-27 differs from T448's whole Pliny (9/7 vs 8/8). The refutation bar uses T448's numbers as written.
- A is chosen on 7-10 misses with 5 seeds each; per-seed spread is 1-2 misses, comparable to differences between points.

## Files
- `~/w65/scripts/t449_formula_copy.py` (stages: controls, grid, final, explore, lowp)
- `~/w65/results/t449/`: `plan.md`, `controls.md`, `grid_A.md/.json`, `results.md` (also `t449.md`), `final_B.json`,
  `explore_B.md/.json`, `explore_lowp.md`, `sources.md`, logs
- Run: `cd ~/v/vr && nice -n 10 python3 -I -B -u ~/w65/scripts/t449_formula_copy.py . ~/w65/dl/bible ~/w65/scripts ~/w65/dl ~/w65/results/t449 STAGE`

## Open leads
- Line-aware copying (source window reset at line start, as the Voynich's reset of 0.00 implies). Needs copying inside the wrap step.
- A copy rate near .03 with k=10 (near-repeats +7% A, +19% B) combined with word-level copying that keeps the type count down.
- Types per 10k (5,000 vs 2,300) is the largest unmoved gap: Latin's vocabulary, not copying, drives it. Try copying whole words
  (p of exact repeats) beside one-sign variants.
