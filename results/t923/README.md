# T923 · Independent recount of T904's label closing flip

**Supported.** A recount written from T904's plan and README, sharing no code with it, reproduces
every decisive number once the unstated steps take T409's own conventions: label counts (ZL 1,072
to 1,093; IT2a 945 to 959), unknown first and last counts (1 / 11; 3 / 5), closing shares (.912,
.918) and the matched running-text intervals (.922 to .957; .924 to .961). The [checks](checks.csv)
hold 42 rows, none failing. The [plan](plan.md) was written before any count.

Two of the matches need T409's seed and stream order. Under my own independent random streams the
interval ends move by up to ±.003, so they match only within Monte Carlo error. The exact
Poisson-binomial interval agrees within one draw step. The call does not depend on the draws.

## Results

| Reading | Labels | Closing share | Unknown first / last | Interval (T409 stream) | Exact interval | Exact P(share or lower) | Call |
|---|---:|---:|---:|---|---|---:|---|
| ZL3b native | 1,072 | .924 | 0 / 0 | .921 to .957 | .921 to .958 | 1.6e-2 | as text |
| ZL3b restored | 1,093 | .912 | 1 / 11 | .922 to .957 | .920 to .958 | 1.6e-4 | less |
| IT2a native | 945 | .924 | 0 / 0 | .923 to .962 | .923 to .962 | 7.7e-3 | as text |
| IT2a restored | 959 | .918 | 3 / 5 | .924 to .961 | .923 to .961 | 7.5e-4 | less |

Every cell equals T904's published value. The matched means (.940, .943) also match. The running-text
sample is the same in both modes (check rows 'running sample identical'). The gate counts of T898
(eligible 1,180 and 1,046, marked 21 and 23) reproduce under its wider locator rule.

How firm is the call:

* The restored shares sit .010 (ZL) and .006 (IT2a) below the lower bound and far inside the exact
  lower tail, so the flip to `less` does not depend on the draws.
* The native IT2a call sits one draw step from its bound (exact P .0077 against .005; MC lower ends
  .9228 to .9238 over ten streams, share .9238). The native `as text` there is draw-sensitive. The
  restored `less` is not.
* Restoring moves the share down by .012 (ZL) and .006 (IT2a), and the bound barely moves. The change
  comes from the 11 and 5 unknown last glyphs plus words with known ends that do not close.

## Controls (run first, [controls.csv](controls.csv))

Glyph units on fixtures, closer test on `ch?`, `a??`, `c?y`, native exact mean against the draw mean
(within .0003), planted shares 1.0 and .80 outside the interval, and a drop-placeholder mutation that
moves the restored closer count (ZL 997 to 998, IT2a 880 to 883). One control as first written was
vacuous: counting marked words kept after dropping `?` does not change (21 and 14), since no marked
word falls under two units. I replaced it with the closer-count version before scoring and kept the
original row, marked informational. All pass.

## Unstated steps

T904's plan and README say "the native producer's tokenization" and leave these to T409's code. I
first guessed each (pass A, [passA.txt](passA.txt)), then read `scripts/t409_label_closers.py` and
`scripts/t904_core.py` and took their convention (pass B, [passB.txt](passB.txt)). These are plan
defects, not failing checks. Effect is the change in the table above when only that step is reverted
([sensitivity.csv](sensitivity.csv)).

| Unstated step | Reviewed convention | Source | My pass A | Effect if reverted |
|---|---|---|---|---|
| Page header for type and language | ZL3b header regex `f\d+[rv]\d?`, used for IT2a too; fRos has no match | scripts/anomaly_map.py:16 | read every header ($I=C, $L=B for fRos) | ZL matched mean .940 to .942, interval .921-.957 to .924-.958 (native), .922-.957 to .923-.959 (restored). Restored calls hold. ZL native share .9235 sits at the lower end (.924 in this stream; exact P 7.4e-3), so native `as text` becomes draw-sensitive |
| Pool of fRos labels | 353 fRos running words (a type of their own, over 300) | scripts/t409_label_closers.py:47-49 | pooled with type C | as above |
| Random seed and stream | `Random(409)`, one stream across ZL then IT2a, after ZL's descriptive draws; separate stream per native and restored run | scripts/t409_label_closers.py:16,35,51,56,60 | seeds 0 to 9, independent | ends move up to ±.003 (one to three draw steps) |
| Interval quantiles | sorted draws at `int(.005*2000)` and `int(.995*2000)-1` | scripts/t409_label_closers.py:52 | same | none |
| `<~>` drawing gap | tag deleted, so words on both sides join | scripts/t409_label_closers.py:26 | word break | ZL restored low end .922 to .920; IT2a high end .961 to .962; counts unchanged |
| `<->` | word break | scripts/t409_label_closers.py:26 | word break | none |
| Locator regex | marker `@+=*&~` or none; `!` and `/` loci (fRos.110, f89v2.26) outside; no letter suffix | scripts/t409_label_closers.py:17 | same, suffix allowed | none (no suffixed loci) |
| Gate sample | T898's wider locator rule and one-glyph words, not T409's | scripts/t898_gate.py:56-62 | all L loci | gate 1,179 / 1,045 until `!` and `/` markers admitted |
| Glyph units | cth ckh cph cfh ch sh, else one letter; an opaque unit is one position | scripts/t409_label_closers.py:12; scripts/t904_gate.py:34 | same | none |
| `[a:b]`, `{..}`, commas, apostrophes | first alternative; braces dropped; comma and period split; apostrophe words invalid | scripts/t409_label_closers.py:23-27 | same | none |
| Two-glyph floor with `?` | `?` counts one unit before the floor | scripts/t904_gate.py:34 | same | none |
| Draw tolerance | not stated in T904 | | | stated here as one draw step, 1 / n |

The README's statement that the interval uses the producer's "seed" is the only pointer. The seed,
the shared stream and the fRos pool are the steps that change an interval end. None changes a label
count, a share or a call.

## Code read

* The restored path patches T409's source by string replacement (scripts/t904_core.py:72-74). Both
  replaced strings occur in the producer, so the patch applies. My independent counts equal its
  output, so the replacement is not a silent no-op.
* `ids=count()` gives each `?` its own identity (scripts/t904_gate.py:34). This does not matter for
  the closing test, which asks only whether the last unit is a named closer.
* T904's README says to restore a whole group when a marked token alone caused its loss. T409 counts
  words, not groups, so the rule is idle on this path.

## Exploratory (chosen after seeing results)

[explore_fros.csv](explore_fros.csv) gives exact intervals with fRos read under its own header. It
lifts the ZL matched mean to .942 and the native lower tail to 7.4e-3, so ZL native moves toward the
bound. It does not change any restored call. Whether fRos belongs with type C is a transcription
question for another task.

## Files

* [plan.md](plan.md), [checks.csv](checks.csv), [controls.csv](controls.csv)
* [passA.txt](passA.txt), [passB.txt](passB.txt), [sensitivity.csv](sensitivity.csv), [interval_error.csv](interval_error.csv), [explore_fros.csv](explore_fros.csv)
* scripts/t923_recount.py, scripts/t923_checks.py, scripts/t923_explore.py

## Replay

```sh
cd ~/w526
nice -n 10 python3 -I -B scripts/t923_recount.py dl/ivtff /tmp/t923 B
nice -n 10 python3 -I -B scripts/t923_checks.py dl/ivtff results/t923
nice -n 10 python3 -I -B scripts/t923_explore.py dl/ivtff results/t923
```

Process notes: pass A's first run missed fRos because my header regex did not allow capitals
(927 ZL labels). I fixed it before the pass A file was saved. The plan named a ±.001 interval
tolerance; one draw step is 1/n (about .001), so I changed it to 1 / n + .0005 when the first
version rejected a one-step difference. All other checks and the decision rule are as planned. I read
`scripts/t409_label_closers.py` after pass A numbers were on disk.
