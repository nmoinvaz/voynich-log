# T1561: recount of T520 (F594)

**Verdict: supported.** All 26 deciding values match, the gates follow and the call is
control-failed. Nothing labeled by hand was scored.

## Deciding values

Judged under T520's conventions, on my own plant seeds.

| Planted o-to-a | T520 | Recount | Same plant seeds | My plan's conventions |
|---|---:|---:|---:|---:|
| 0% | 0 | 0 | 0 | 0 |
| 5% | 4 | 5 | 4 | 10 |
| 9% | 16 | 15 | 16 | 14 |
| 10% | 20 | 19 | 20 | 18 |
| 20% | 20 | 20 | 20 | 20 |

Counts are detections at p < .01 out of 20.

| Value | T520 | Recount |
|---|---:|---:|
| Pages, lines | 32, 377 | 32, 377 |
| raw, aonly, slot at 5% | 1, 5, 7 | 0, 7, 7 |
| Negative: oa, aonly, slot, raw, erun, final | 0, 0, 0, 1, 0, 1 | 0, 2, 1, 0, 0, 0 |
| `a` residual sd, in-sample | .0063, .0058 | .0063, .0058 |

Every estimator misses the bar of 16 at 5%. The oa negative control passes, with 2 of 20 at p < .05,
which is the most its rule allows.

The counts committed before reading T520's code also pass every deciding count, gate and the
call. They give more detections at 5% (10 of 20) than T520's 4, inside the tolerance of 11.95.
Their `a` in-sample sd is .0062, which matches F594's .006 but not the .0063 and .0058 in
`spread.log`.

## Reproduction

With T520's conventions the loader gives 15105 glyphs and the page means and sds of `o` and `a` to
full precision. With T520's plant seeds, 126 of 136 counts are equal and none differs by more
than 2. The committed loader keeps brace letters and reproduces the log, so no older loader is
needed.

## checks.csv

225 of 228 rows pass. None of the failures decides.

- `results/t520/spread.log:6` and `:7`: binomial sds .01489 and .04961; recount .01498 and .04953.
- `findings.csv:595`: see the first text slip.

## Text slips in T520's files

1. `findings.csv:595` (F594): "after context adjustment (sd .006)" is the in-sample table that
   `results/t520/plan.md:25-26` calls optimistic. The leave-page-out estimator that was run has
   sd .0071 for `a`. The finding's claim is unaffected: the detection counts come from the
   estimator itself.
2. `results/t520/plan.md:29-44` does not say that a cell with a baseline under 20 backs off to a
   coarser one.
3. `results/t520/spread.log`: no script for it is saved. Its `pos` is the paragraph-first flag,
   its `e` rows are the `e` glyph rate, and its binomial sds do not reproduce.

## Unstated steps

See `unstated.csv`. The toggles behind its effects are in `toggles.json`.

## Commands

Run from the worktree root. `<scratch>` is a directory for the second run.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1561_anchors.py` | 0 |
| `python3.14 -I -B scripts/t1561_recount.py plan results/t1561 measure` | 0 |
| `bash scripts/t1561_run.sh <scratch>` | 0 |

`t1561_run.sh` runs every recount, the toggles and the checks twice at nice 10 and compares them
with `cmp`. All comparisons are identical. Python runs with `-I`, so each process gets a new hash
seed; no value moved.

## Files

- `plan.md`: committed before any count.
- `counts_plan.*`, `counts_oldbrace.*`: the plan's conventions, and braces deleted. Committed and
  pushed before T520's code was read.
- `counts_code_own.*` (deciding), `counts_code_same.*`: T520's conventions.
- `toggles.json`, `unstated.csv`, `checks.csv`.

## Exposure and departures

- No t520 or t496 script was opened before the counts were pushed. None was imported or run at any
  point.
- T520 imports `t459_hands.py`, `t496_hands_in_B.py`, `t130_133.py` and `vx.py`. In this task none
  was opened before the counts were pushed. The coordinator says this runner read `vx.py` in earlier tasks, and
  its notes list an earlier T133 recount. My plan's loader differs from theirs on unreadable words
  and `<~>`.
- Memory notes about an inherited loader were seen before the plan (`plan.md`, "Read so far").
- `scripts/t1561_recount.py` gained an import guard after its counts were committed. Its outputs
  are unchanged.
- The issue names surface-laptop-4 and Python 3.10. This ran on a Mac with Python 3.14.
- The plan's loader grid missed the 15105-glyph anchor. The closest combination (entities dropped,
  15206 glyphs) was used for `counts_plan`, as the plan says.
