# T1394 plan (frozen before any count)

Issue #997, recount of T164 and T165. Runner: surface-laptop-4, Python 3.10.0 standard library, one
process at below-normal priority. Branch runs/i997-t1394. Solver commit (`git log -1 --format=%h -- solver`):
73d38a1c, not built: the task is stdlib-only and writes only t1394 files.

## Read before the counts

Issue body, tasks.csv rows T164, T165, T1394, findings F166 and F167, and the T164-T165 section of
results/t162_169.md. While printing that section, the line below its table also printed
(T164 r .2746, T165 r .2651, Latin control r .0178 and 1.0042). No script, count or other
write-up was read. Earlier issue read: #961 (T1358) closing summary only, which says the spot counts rest on
ch, sh and benched gallows counting as one glyph. Its README, scripts and tables are unread.

## Targets (printed values)

| Value | Target |
|---|---|
| T164 comma spots | 2,420 (exact) |
| T164 excess: commas / clear spaces / within-word | +.517 / +.161 / +1.456 |
| T164 r | .27 |
| T165 one-only spots | 796 (exact) |
| T165 excess: one-only / both-clear / none | +.503 / +.173 / +1.417 |
| T165 r | .27 |
| Calls | both undecided: .25 <= r <= .5 |

## Rule as I read it

1. Pair a = glyph before a spot, b = glyph after it. Edge MI excess = plug-in MI (bits) of the (a, b)
   pairs of a sample minus the MI after permuting b within that sample.
2. T164 classes: comma spot (ZL3b `,` between two words on one line), clear-space spot (`.`), within-word
   spot (two adjacent glyphs of one word). N = number of comma spots. One draw = a sample of N pairs from
   each class (all of the class when it has exactly N) and one shuffle each. 20 draws, mean excess per
   class. r = (comma - space) / (within - space) from the three means.
3. T165: ZL3b and IT2a lines with the same page and line number whose glyph strings are equal once
   spaces (`.` and `,`) are removed. A spot is the gap between adjacent glyphs. Class both = space in both,
   one-only = space in exactly one, none = space in neither. N = number of one-only spots. Same draws and
   same r with (one-only - both) / (none - both).

## Blind-pass conventions (chosen now, each a toggle in the script)

| # | Step the report leaves open | Blind default | Alternatives measured |
|---|---|---|---|
| 1 | pages | `f\d+[rv]\d?` only | all pages |
| 2 | loci | type letter after the marker starts with P | all loci |
| 3 | glyph | `cth ckh cph cfh ch sh @NNN; [a-z]` | one per character |
| 4 | `[a:b]` | first reading | second |
| 5 | `{...}` | keep letters, drop braces | delete the letters inside |
| 6 | `'` | dropped | kept as a glyph |
| 7 | `?` and other non-letters | a pair needs two readable glyphs | `?` is a glyph |
| 8 | `<->` | hard break, no pair across it | acts as a space |
| 9 | `<~>` | removed (words join) | acts as a space |
| 10 | T165 matching with `?` | a line with `?` in either file matches only if the strings are equal | wildcard |
| 11 | comma in T165 | counts as a space | counts as no space |
| 12 | shuffles per draw | 1 | 10 |
| 13 | seeds | `random.Random("1394:class:draw")`, sample by `sample`, shuffle by `shuffle` | other seeds |

Count steps 1 to 11 against 2,420 and 796 first; only conventions that change a count or a mean enter the
unstated-steps table with their measured effect.

## Tolerances (draw-based values)

SE_own = sd of the 20 draws / sqrt(20); the target reports no SE, so SE_target = SE_own * sqrt(20/20) =
SE_own. Tolerance = 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit (.0005 for an excess,
.005 for r). SE of r: jackknife over the 20 draws (leave one draw out, recompute r from means).
Spot counts must match exactly.

Deciding rows: both spot counts (exact), the six excess means, the two r values, and the two calls (own r
between .25 and .5). The calls follow only if the own r lies in that window. Reported beside: an extra run
of 500 draws for a tighter mean, and the committed loader's values if the logged values need an older loader.

## Verdict rule

supported if every deciding value matches and both calls follow; refuted if one fails under that reading,
with a concrete case (file:line in checks.csv); undecided if a check cannot run. Plan frozen once pushed;
later conventions go in the README as fitted.

## Files

scripts/t1394_recount.py (DL OUT [--set k=v]), scripts/t1394_compare.py, results/t1394/{plan.md,checks.csv,
unstated.csv,README.md}. Two runs byte-identical.
