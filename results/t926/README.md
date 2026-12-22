# T926 · Does an independent read confirm T917's sampler-order census?

**Supported.** All 14 primary units get sorted, first-occurrence or other ordered input.
None gets set order. Source reading and a two-seed run agree on every unit.

Rule (fixed in [plan.md](plan.md) before any reading): supported if every unit's ordering argument
holds, refuted if any unit receives set order (file:line), undecided if a unit cannot be resolved.

## Method

1. Read `results/t917/README.md` and `inventory.csv` only. Opened each listed source path and the
   helpers each draw goes through (including `t661_mass.py` and `t619_plume.py`, which
   T917's `sources.csv` does not list).
2. For each unit, followed the list or dict that reaches a seeded draw back to its build site.
3. Ran each producer's sampling step under `PYTHONHASHSEED=1` and `=2` and compared digests of
   the input populations and the draws, stage by stage ([probe](../../scripts/t926_probe.py),
   [compare](../../scripts/t926_compare.py), logs in [logs/](logs)).
4. Reading was done before the runs. T917's `gate.csv` and its scripts were not opened.

## Controls (run first, kept)

| Control | Seed 1 | Seed 2 | Expected | Result |
|---|---|---|---|---|
| `list(set(words))` then seeded draws | 3fd10781865b163c | 9d85867bae65fe5a | differ | pass |
| `sorted(set(words))` | 08459bac0b88aa75 | 08459bac0b88aa75 | same | pass |
| first-occurrence list | 30ddf155ce9c33df | 30ddf155ce9c33df | same | pass |
| T705 `strata` forced into set order (mutant) | 5a3b7186bebc3eae | d5b89f223b7d01ae | differ | pass |
| T705 `strata` as written | 609daae54f732ba8 | 609daae54f732ba8 | same | pass |

The mutant shows the probe would catch set order in a real producer. Output:
[control_output.txt](control_output.txt), [mutant_output.txt](mutant_output.txt).

## Results

| Unit | Task | T917 class | T926 class | Decisive lines | Stages compared | Differ |
|---|---|---|---|---|---:|---:|
| U01 | T661 | sorted | sorted | t661_sampler.py:26,52,77 | 16 | 0 |
| U02 | T667 | first occurrence | first occurrence | t663_length.py:23,26,83 | 7 | 0 |
| U03 | T672 | first occurrence | first occurrence | fold.py:26-43,127,144 | 5 | 0 |
| U04 | T678 | first occurrence + sorted | same | t375_final_forms.py:36-43; t678_hands.py:141,164 | 26 | 0 |
| U05 | T681 | first occurrence | first occurrence | t681_gaps.py:26-37,143-153 | 9 | 0 |
| U06 | T688 | first occurrence | first occurrence | t687_slope.py:128,135; t663_length.py:23 | 5 | 0 |
| U07 | T697 | first occurrence | first occurrence | t697_second.py:14,104,109 | 3 | 0 |
| U08 | T700 | first occurrence | first occurrence | t700_hands.py:178,199-207; t383_context.py:112 | 12 | 0 |
| U09 | T702 | sorted | sorted | t702_rho.py:106,130,140-150 | 6 | 0 |
| U10 | T704 | first occurrence | first occurrence | t704_first.py:68-71 | 10 | 0 |
| U11 | T705 | sorted | sorted | t705_break.py:60,85,117 | 6 | 0 |
| U12 | T707 | sorted | sorted | t707_position.py:70,90,138,214,285 | 17 | 0 |
| U13 | T708 | sorted | sorted | t708_glance.py:135,214; t705_break.py:60 | 6 | 0 |
| U14 | T711 | first occurrence | first occurrence | t711_gaps.py:87-99,108,129,200 | 11 | 0 |

139 stages, 0 differ. Per-unit hazards and line references are in [checks.csv](checks.csv).
No failing case, so no refuting file:line.

The sets and set comprehensions that exist in these paths are all one of: wrapped in `sorted()`
before use, tested for membership only, used for counts or printed sizes, or part of a
brute-force fixture. `PLANTS` (t687_slope.py:18) is the closest call. It is a set of
strings, but only `key in PLANTS` reads it (t687_slope.py:138), and `plant()` draws no random
numbers, so the draw stream does not depend on it.

## Agreement with T917

T917's classification matches mine unit by unit. Its "page sets supply counts only" claim for
T667/T688/T697/T704 holds. Its claim that T678 sorts page keys holds (t678_hands.py:164).
Two details it leaves implicit:

- T678's head order in the shuffle (t375_final_forms.py:36-43) is first occurrence of each head,
  not sorted. This is ordered input, so it still passes.
- T707's `plant` (t707_position.py:125-138) builds `options` from dicts keyed by pair. These
  dicts are filled in position order via `setdefault`, so iteration order is first occurrence.

## Unstated steps (plan defects, not failing checks)

The reviewed plans do not fix these parse steps. I took each unit's own convention.
The order claim does not depend on them, but the populations do.

| Step | `fold.py` (T672) | `t328_gap_junction.lines` (T678, T708) | `t659_final.read` / `gc.iv.read` (T661, T681, T711, T663 chain) |
|---|---|---|---|
| Glyph units cth ckh cph cfh ch sh | regex `cth\|ckh\|cph\|cfh\|ch\|sh\|[a-z]` (fold.py:23) | `vx.glyphs` (same TOK regex) | `vx.glyphs`; T661 maps bench gallows to the gallows letter (t661_load.py:11-16) |
| Alternatives `[a:b]` | first reading (fold.py:33) | first reading (t328:20) | not read here |
| `{..}` | content deleted (fold.py:35) | content kept (t328:22) | not read here |
| Commas | word break | word break | `seps` kept, word break only if `.` or `,` by unit |
| `<->` | word break | gap flag | not read here |
| Apostrophes and non-`[a-z]` words | word kept as `None` placeholder (fold.py:40) | word dropped, neighbors close up (t328:22-25) | word set to `None` unless `old.opening(w)` |
| fRos page | no special case | no special case | t700 drops pages without a digit hand (t700_hands.py:43-46) |

`fold.py` and `t328` treat `{..}` and non-alphabetic words differently. This only matters for
what the populations are, not for their order.

## Limits

- Two hash seeds, Python 3.13.17, one numpy. Other versions are not covered.
- The probe runs each unit's sampling step, not every phase. T678's full gate, T700's
  calibration and the T711 gate controls were read, not rerun.
- The ordinary-manuscript panels used by T663, T667, T687 and T688 need downloads that are not
  on this machine (`/home/sprite/w68/dl/...`). Their code (`t663_lines.py:sources`, `manuscripts`)
  sorts its file globs and keeps text order, but it was not run. They are not primary units.
- The loaders upstream of the ZL streams (`gc.iv.read`, `roles.original.T.build`,
  `t637_openings`) were checked only by digest, not read line by line. Their outputs are
  identical across seeds (stages `paras`, `paragraphs`, `records`, `groups`).
- `python3 -I` ignores `PYTHONHASHSEED`. The run pattern in the task brief and the replay commands in
  T917's README use `-I`, so each such run draws a fresh random hash seed. This does not change the
  verdict. It means a byte-for-byte replay already tests order across seeds, which supports the claim.
  My probe uses plain `-B` to pin the seed.
- The tests are by digest of `repr`, so a difference below float repr precision would show.
  A match is a strong sign of identical draws, not a proof for all seeds.

## Files

- plan.md, checks.csv, README.md, control_output.txt, mutant_output.txt, logs/ (28 probe logs)
- scripts/t926_control.py, t926_probe.py, t926_compare.py, t926_mutant.py

The probe imports and runs the reviewed producers' functions. It does not edit them.
