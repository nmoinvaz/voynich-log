# T1467 (issue #1070): independent recount of T421d and T421d2

## Verdict: refuted, narrowly

One deciding row fails in my independent-draw run: the T421d2 control for ZL `x`.

| | Reports | Own run (2,000 draws) | Own run, 4 seeds x 20,000 draws |
|---|---|---|---|
| ZL `x`, share of other units under the slip bar | 0.87, FAIL (needs 0.90) | 0.9000, pass | 0.9000 (FAIL), 0.9033, 0.9044, 0.9017 (pass); mean 0.9023 |
| ZL `x` reading | control-failed | not a slip of its nearest unit | |
| T421d2 Verdict line for `x` | control-failed (ZL, IT2a) | undecided (ZL not a slip of its nearest unit, IT2a control-failed) | |

The reported 0.87 is 1.3 SE below a true share of about 0.902, so the ZL `x` call sits on the 0.90 edge and does not
survive a new draw stream. The values agree within tolerance. The pass flag, the reading and the Verdict line are
exact rows in the plan, so the plan's rule says refuted, with this case.

What stands:

- The committed procedure, rebuilt from the reports and replayed with its draw order and seeds, reproduces every
  printed number of both reports. All 30 table rows and both Verdict lines are byte-identical.
- All token counts, A/B splits, best units and LLs, c* choices, before and after shares, pass flags and readings
  match in the own run, except the three ZL `x` rows above (273 of 276 checks, 249 of 252 deciding).
- No other cell changes call. `g`, `c`, `h` are not slips of their nearest unit; `b` is a slip of `y` (ZL only);
  `j` is control-failed; `x` is never a slip of its nearest unit. T421d (pooled bar) fails all ten controls in both runs.
- The loader needed no older brace reading: the committed one (braces keep their letters) reproduces the reports.
  Deleting brace letters breaks 17 + 9 table lines (below).

## What ran

| Run | Command | Exit | Time |
|---|---|---|---|
| Blind pass, all pages | `blind0/recount_all_pages_100draws.md` | 0 | not timed |
| Blind pass, A/B pages | `blind1/t1467_recount_blind.py` | 0 | 59 s |
| Toy check | `t1467_recount.py --toy results/t1467/toy` | 0 | seconds |
| Replay | `t1467_recount.py DL results/t1467/replay --mode replay` | 0 | ~90 s |
| Own run 1 and 2 | `t1467_recount.py DL results/t1467/own1 --mode own` (and `own2`) | 0, 0 | ~8 min each |
| Toggles | `t1467_toggles.sh DL results/t1467/toggles` | 0 | ~7 min |
| ZL `x` edge, 4 x 20,000 draws | `t1467_zlx_edge.py DL results/t1467/edge 20000` | 0 | ~14 min |
| Compare | `t1467_compare.py . results/t1467 replay own1 own2` | 0 | seconds |

`own1` and `own2` are byte-identical (`recount.json`, both tables). `checks.csv` lists all 276 checks with the report
line of every case (`results/t421d/t421d.md:N` or `results/t421d2/t421d2.md:N`). Failing cases:

| Report line | Case |
|---|---|
| `results/t421d2/t421d2.md:8` | ZL `x` pass flag: reports FAIL, own run pass |
| `results/t421d2/t421d2.md:8` | ZL `x` reading: reports not scored, own run not a slip of its nearest unit |
| `results/t421d2/t421d2.md:18` | T421d2 Verdict line for `x` (follows from the row above) |

Draw-based checks use the plan's tolerance with the SE rules written before any count. Targets ran 200 draws for
controls and 1,000 bootstraps (read from the reviewed code after my counts were pushed; the plan said it would be reset then).
All draw-based rows pass in both own runs. The exploratory rows (closest-unit values, T421d prose sentences) pass too.

## Unstated steps taken from the reviewed code

Differing lines = table rows and Verdict lines of `t421d` / `t421d2` that change when that one convention is changed
back (replay mode, same stream). T421d has 21 such lines (20 rows and the Verdict), T421d2 has 11.

| # | Step | Plan's blind reading | Reviewed code | Differing lines if changed (d / d2) |
|---|---|---|---|---|
| 1 | Pages | all pages | pages whose header has `$L=A` or `B` only (n for ZL `g` is 114, not 121 on all pages) | counts break (blind pass 0) |
| 2 | Smoothing | add-1 | add-0.5; vocabulary sizes counted over all tokens | 20 / 7 |
| 3 | Planted tokens | stay in their source's model | removed from the source's model while scored, then restored | 16 / 8 |
| 4 | Percentile | linear interpolation | nearest rank, `sorted[int(round(q*(n-1)))]` | 6 / 1 |
| 5 | Braces `{x}` | letters kept | letters kept (the committed reader; deleting them is the older one) | 17 / 9 |
| 6 | `<~>` | joins | joins; `<->` splits | 2 / 1 |
| 7 | Support | refit all 20 units on a page resample | resample the glyph's own pages (`r.choice(pages)` once per page, 1,000 times), score under the fixed full models | not run: the refit replay passed 35 minutes without finishing and was stopped; the blind pass used refit and differed in LLs, confounded with add-1 |
| 8 | Letter control | best other-unit LL of the same sample | a second `r.choice(cands)` and a new sample, scored against the other candidates | not toggled |
| 9 | Pass thresholds | named >= 0.90 | named >= 0.8; T421d2 negatives under the bar >= 0.9; T421d letter 95th below slip 5th | not toggled |
| 10 | Candidates | 20 commonest with >= 200 tokens, ties by name | `Counter.most_common` order, ties by first appearance; excludes g x b j u z v c h | not toggled |
| 11 | Rare list | six named glyphs, n >= 10 | nine (adds u z v), n >= 10; u, z, v have n < 10 in both transcriptions, so no cell changes | none |
| 12 | Draw order | not stated | one stream per report, ZL then IT, glyphs in rare-list order; per glyph the control loop, the bootstrap, then the glyph's own plants; T421d2: bootstrap, 200 plants of c*, 200 negatives | replay only |
| 13 | Seeds | mine | `Random(4214)` and `Random(42142)`; replay only | replay only |
| 14 | Samples | n random tokens | `r.sample` on the file-order token list of the source unit | replay only |
| 15 | T421d reading | not stated | slip of c* if support >= 0.8 and LL >= bar; own sign if LL <= letter 95th; else between | not toggled |
| 16 | T421d2 reading and closest | not stated | slip of c* if support >= 0.8 and LL >= bar; not a slip if LL < bar; else undecided; closest = highest mean negative LL, negatives scored under c* only | not toggled |

Steps 2 to 7 were fitted (7 is adopted without a toggle run). I took them from the reviewed code after the blind pass failed on LLs (second decimal),
so a match under them is not independent confirmation. Steps 8 to 16 were read from the code, not tested.

## How independent

- Blind pass 0 (all pages) failed the counts. Blind pass 1 (A/B pages, add-1, refit bootstrap, linear percentiles)
  matched every count, A/B split and before/after top-3 share. Its LLs differed in the second decimal (ZL `g` under `m`:
  -5.23, report -5.42), and the T421d2 call for `x` differed between layouts (ZL FAIL, IT pass).
- The replay uses my own implementation with the reviewed conventions and stream. It is a check that my code does what
  the committed code did, not a check that the committed code is right.
- The own run uses its own seeds (`t1467:d`, `t1467:d2`), 2,000 draws and 2,000 bootstraps. It is the independent test
  of the draw-based numbers.
- Before counting, the toy corpus passed: a glyph planted as slips of unit `a` was read "slip of a" with the control
  passing, and a glyph with its own place profile was read "not a slip of its nearest unit".
- Toggles (negative control): every one of steps 2 to 6 breaks the replay match, so the comparison can fail.
  The counts are in `toggles/diff_counts.txt`.

## Exposure

I read `t184_192.py`, `t156_161.py`, `t162_169.py`, `t051_uniformity.py`, the t044 spectrum and the T110/T116 code in
earlier tasks. In this task I read the T421 closing summary (#46, `results/t421/SUMMARY.md`) and tasks.csv row T421
before planning. After my counts were pushed I read `t421d_rare_contexts.py`, `t421d2_rare_contexts_bar.py`, the model,
plant and bootstrap parts of `t421a_g_as_m.py`, the `lines` function of `t328_gap_junction.py`, `vx.glyphs` and the head of
`mx.py` and `vx.py`. I did not run any of them and did not read T1457 or T1459 work.

## Files

```
scripts/t1467_recount.py   recount (own and replay modes, toggles, toy)
scripts/t1467_compare.py   parses the reports, writes checks.csv
scripts/t1467_toggles.sh   one-convention-changed replays
scripts/t1467_zlx_edge.py  ZL x control at 20,000 draws
results/t1467/plan.md      frozen plan (9b4f49d5)
results/t1467/blind0, blind1   blind passes
results/t1467/toy, replay, own1, own2, toggles, edge   run outputs
results/t1467/checks.csv, compare.md
```
