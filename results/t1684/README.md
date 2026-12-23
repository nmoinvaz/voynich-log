# T1684: independent recount of T1631 (twin form copied from the line above)

**Verdict: supported, with one conditional row.** Every exact value of T1631 reproduces to its last printed
digit, and every draw-based value falls inside the pre-written tolerance. The control passes at 20 of 20
and 0 of 20. The call (`refuted`, p above .05) follows only under one of two readings of an unstated step.
Under the reading that also reproduces the printed null mean and excess digit for digit (B), own p is
.0505 and the call is `refuted`. Under the reading I declared first (A), own p is .0494 and the rule gives
`mixed`. Choosing B after seeing A's call row is exploratory. The reviewed scripts were not supplied, so
the convention is inferred from printed digits, not read from code.

Rule, tolerances and the two readings: `plan.md` (written before any count). Data: `dl/ivtff/IT2a-n.txt`.
Script: `scripts/t1684_recount.py` (modes twins, obs, null, control), `scripts/t1684_report.py`.
`blind.csv` (reading A, saved before the extra draws and the reading-B rows) and `blind_1400k_draws.csv`
(first save, 1.4M draws) hold each deciding number; `checks.csv` lists every check with its location.
The reviewed task's scripts were not in the worktree, so none was read.

## Exact values

| Value | T1631 | Own | Match |
|---|---:|---:|---|
| P-record lines / eligible (4+ words) | not printed | 4,118 / 3,884 | n/a |
| Eligible words / mid-line tokens | not printed | 33,824 / 26,056 | n/a |
| Twin pairs ch/sh, o/qo, t/k | 18, 23, 22 | 18, 23, 22 | yes |
| Vertical pairs ch/sh | 1,386 | 1,386 | yes |
| o/qo | 2,090 | 2,090 | yes |
| t/k | 1,659 | 1,659 | yes |
| pooled | 5,135 | 5,135 | yes |
| Share ch/sh, o/qo, t/k, pooled | .5534, .5746, .5949, .5755 | .5534, .5746, .5949, .5755 | yes |
| Line two above, pairs 1,004 / 1,532 / 1,187 / 3,723 | same | 1,004 / 1,532 / 1,187 / 3,723 | yes |

No set or dict order enters a result. Observed counts and twin list are byte-identical under hash seeds 0 to 4.

## Null and p (pooled, IT2a)

| Reading | Lower lines | Null mean | Excess | Hits | Draws | p | SE of p | Call |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| T1631 as printed | n/a | .5634 | +.0121 | 517 | 10,000 | .0518 | .0022 | refuted |
| A: upper line must be eligible | 3,104 | .5633 | +.0122 | 148,237 | 3,000,000 | .0494 | .00013 | mixed (.05 is 4.7 SE above) |
| B: upper line may be ineligible | 3,141 | .5634 | +.0121 | 54,510 | 1,080,000 | .0505 | .00021 | refuted (.05 is 2.2 SE below) |

Own null SD of S is .0074. Draw-based tolerance (4 SE of the difference plus half a digit) is .00035 for
null mean and excess, and about .009 for p. Own p under both readings is inside it, so p matches under
either reading. Only the call differs. A 10,000-draw run lands above .05 about 60% of the time under B
and about 40% under A, so T1631's `refuted` rests on its draws as well as its rule.

By class (reading A, 3,000,000 draws; not deciding):

| Class | Pairs | Share | Null mean | Excess | p | T1631 excess / p |
|---|---:|---:|---:|---:|---:|---|
| ch/sh | 1,386 | .5534 | .5448 | +.0086 | .269 | +.0084 / .272 |
| o/qo | 2,090 | .5746 | .5543 | +.0204 | .0346 | +.0204 / .035 |
| t/k | 1,659 | .5949 | .5904 | +.0045 | .360 | +.0045 / .362 |

Line two above (80,000 draws, reading A): pooled excess +.0191, p .0119 against +.0189, .0127; o/qo p .0004
against .0006; all inside tolerance.

## Control (run first, kept)

20 copies per arm, own draws, 10,000 null draws each, full rule, bar 18 of 20 planted and at most 1 of 20 unplanted.

| Arm | Passes | T1631 | Mean excess | T1631 | Own SD |
|---|---:|---:|---:|---:|---:|
| Planted (.10 copy) | 20 | 20 | +.0414 | +.0465 | .0077 |
| Unplanted | 0 | 0 | +.0035 | -.0015 | .0064 |

Both gates pass. Mean excesses are inside tolerance (.0098 and .0082). The unplanted mean sits 2.5 own SE
above 0, which does not touch the gate.

## Unstated steps

The reviewed scripts were not supplied. "Effect" = what changes in the printed numbers.

| Step | Reading used | Effect |
|---|---|---|
| Distance test `|r1 - r2| <= .15` | exact rational arithmetic | Binary floats give 5,081 pairs, not 5,135. T1631's counts need the exact test (or an epsilon). |
| Lower line whose upper line has under 4 words | A: dropped from the null set. B: kept in it, observed pairs 0 | Pairs unchanged (5,135). Null mean .5633 (A) or .5634 (B), p .0494 or .0505. Flips the call. B fits the printed digits and the plan's sentence "every lower line that has a line above in its paragraph". |
| Line above | previous P-record line of the paragraph in file order, label lines skipped | none seen |
| Ties in nearest partner | leftmost upper token | none seen |
| Planting loop order (lines, then classes) | lines outer, classes inner | control passes either way (not tested the other way) |
| Candidate pool | eligible lines of the page minus the lower line and its true upper line | none seen |
| Page | locus text before the dot (f67r1 and f67r2 are different pages) | none tested |
| Inline `<@H=n>` tags | removed | none tested |
| Braces, apostrophes, `[a:b]`, `!`, `@NNN;` | do not occur in IT2a P-lines | none; the loader-era question (letters inside `{...}`) cannot change IT2a |
| Twin types dropped for being A and B in one class | none were dropped in IT2a | none |

## Monte Carlo and runs

* A 200,000-draw run was planned; p came out at .0491, below the bar, so draws were raised to 3,000,000
  (reading A) and 1,080,000 (reading B, run after reading B was added). Both extensions followed seeing p, and are labeled so.
* Own seeds 1631 + k for part k; the target's draw order is unknown, so only distributions are compared.
* Two runs byte-identical: `null` part 0 (hash seeds 3 and 1) and `control` parts 0 and 3 (hash seed 3 against 0).
  `null` part 0 gained a `lower_lines` key after the first run; the stored file is the rerun.
* Log files from the parallel runs were deleted after their JSON copies were verified.
* Commands (from the worktree root, `nice -n 10`, at most 4 processes):
  `python3 -I -B scripts/t1684_recount.py dl MODE results/t1684 [args]`, then `scripts/t1684_report.py results/t1684`.
* ZL3b (exploratory in T1631) was not recomputed.

## Open leads

* The call depends on one unstated step and 2 to 5 SE of Monte Carlo error. Reading the T1631 script would settle which convention it used.
* The excess is about o/qo and equally large two lines above, as T1631 noted; a within-paragraph null (candidates from the same paragraph) is the untested alternative.
