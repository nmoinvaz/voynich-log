# T1265 · Independent recount of T619

## Verdict: supported

All slot counts, group counts and gaps in t619.md and F689 match exactly in ZL3b and IT2a. Every
matched-null z is within its preset 3 standard error tolerance. The control counts agree, and the
fixed rule again favors a residual word-pair association.

One of 83 checks fails. It is a stricter printed-rounding check that plan.md added on top of the
issue's rule. F689 (findings.csv:690) gives IT2a's page-matched z as 3.3. The formula value is
3.248975, which rounds to 3.2. t619.md:22 prints +3.25 correctly, so this is a double rounding
(3.249 to 3.25 to 3.3). The same value passes as a matched-null z: 3.2499 against 3.3, a difference
of 0.050 with tolerance 0.053.

plan.md's "refuted: a value fails" clause does not say whether this added check counts. Its
"supported" clause and the issue's rule ask for counts, gaps and draw-based values, and all of
those hold. No tolerance was changed.

## What ran

Python standard library, one process, nice 10, from the worktree root. DL is
~/Source/voynich-log/dl and R is ~/Source/voynich-research.

| Command | Exit |
|---|---:|
| `python3 -I -B scripts/t1265_count.py DL/ivtff results/t1265/blind --blind` (before reading code) | 0 |
| `python3 -I -B scripts/t1265_count.py DL/ivtff OUT` (twice) | 0, 0 |
| `python3 -I -B scripts/t1265_checks.py DL/ivtff OUT` (twice) | 0, 0 |
| `python3 -I -B scripts/t619_plume.py R DL/bible scripts DL` (after the counts) | 0 |
| the same with `--mutate=drop-pair` | 1 |

The two runs' outputs and logs are byte-identical (diff -r, cmp). The T619 script's output is
byte-identical to t619.md. With the pair plant dropped it gives 0 pair detections and stops before
scoring, as its README says. DL/ivtff and R/voynich_20261028/data hold identical ZL3b-n and IT2a-n
files.

The blind output was rechecked against the committed copy after the script gained the reviewed
conventions: counts.csv and controls.csv are unchanged.

## Blind counts

The blind parse (commit 37192ef4) reproduced both reference gaps within 0.001 and the direction
and size of every result. It did not match the slot counts.

| Reading, frame + section + q | Slots T619 | Slots blind | Gap T619 | Gap blind |
|---|---:|---:|---:|---:|
| ZL3b | 5623 | 5260 | 8.192 | 7.893 |
| IT2a | 5668 | 5683 | 7.969 | 7.969 |

Every difference comes from the unstated steps below. Under them all counts match.

## Unstated steps

Per-row effects of undoing each one are in [unstated.csv](unstated.csv).

| Step | Reviewed code | Effect of the other reading |
|---|---|---|
| comma (uncertain space) | ordinary space | large in ZL3b: 5623 to 5239 slots, gap 8.19 to 7.93 |
| `<~>` | deleted, joining the two sides | at most 6 slots |
| lines without Currier `$L` | dropped | up to 147 slots, gap moves under 0.09 |
| page names | `f<number><r or v>` only | at most 5 slots |
| twin frame | all ch/sh masked, plus slot index | reference row only, under 40 slots |

T619's plan.md:11 says "across ordinary spaces". The code also links across ZL's uncertain comma
spaces. Section (`$L`), paragraph loci, the line's q share and the plants matched the blind reading.

## Text slips

- findings.csv:690 (F689): "+6.7, z 3.3" should read z 3.2. Issue #868 repeats it.

No slip found in results/t619.

## Files

- [checks.csv](checks.csv): every compared value with its tolerance and source line.
- [counts.csv](counts.csv), [controls.csv](controls.csv), [controls_seed619.csv](controls_seed619.csv).
- [blind/](blind): counts committed before any T619 or T383 code was read.
