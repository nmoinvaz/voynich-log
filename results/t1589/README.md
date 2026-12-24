## T1589: independent recount of T408 (F432)

### Verdict: refuted, on one value only

65 of 66 checks pass under the tolerances of plan.md. One fails:

| Value | Where | T408 | Recount | Tolerance |
|---|---|---:|---:|---:|
| Latin poured, first line (cut), p | results/t408/t408.md:7 | .072 | .242 | .090 |

It enters no gate and no call. Every paragraph count, every exact last-line JS, every Voynich
value, both gates and both calls (A and B undecided) reproduce. A replay with T408's seeds gives
every value of the report's table to the last digit, the .072 included.

**The plan's tolerance for this row was wrong, and it was not changed.** The observed first-line
value is one random subsample. The plan gave its p only the permutation error,
sqrt(p(1-p)/500), and left out how p moves with that subsample. It did include that term for the
planted row. The issue's rule asks for the error of a draw-based value, so the plan did not
implement it here.

Exploratory, after the checks were seen (explore.json): over 500 subsamples this p has mean .061,
sd .075 and a central 95% range of .002 to .265. With that sd on both sides the tolerance would be
.435, the row would pass and the verdict would be supported.

### What ran

Data: ~/Source/voynich-log/dl (ivtff/ZL3b-n.txt, ivtff/IT2a-n.txt, bible/Latin.xml). Python 3.14
with `-I -B`, standard library only, `nice -n 10`, from the repository root.

| Command | Output | Exit |
|---|---|---:|
| `sh scripts/t1589_run_blind.sh` | blind1, run twice | 0, 0; cmp 0, 0 |
| `sh scripts/t1589_run.sh` | reviewed1, checks.csv, unstated.csv, run twice | 0, 0; checks 0, 0; cmp all 0 |
| `python3.14 -I -B scripts/t1589_checks.py results/t408/t408.md results/t1589/reviewed1.json OUT` | checks.csv, unstated.csv, checks.log, run twice | 0, 0; cmp all 0 |
| `python3.14 -I -B scripts/t1589_explore.py DL results/t1589/explore.json` | explore.json | 0 |

Only one copy of each pair of runs is committed. The checks script was rerun after rows with no
switch were added to unstated.csv; checks.csv did not change (cmp 0).

The pairs of runs took 58 and 85 minutes on a loaded machine, so a single run was over 20
minutes.

The blind pass (commit 40c81957) was pushed before any code body, log or output of T408 or T405
was read. Before the plan, the opening docstrings of scripts/t408_last_lines_sized.py,
scripts/t405_last_lines.py and scripts/vx.py were printed. The blind pass used the plan's own
readings and does not match T408 (for example ZL A last-line JS .3439 against .3784).
reviewed1.json holds the second pass, under the reviewed conventions, with this task's own seeds.
checks.csv judges that pass.

A short probe of the second pass ran alongside the second blind run for about three minutes, so
two processes ran in that window. The probe was stopped and its output not used.

Loader: the reader T408 used (t328_gap_junction.lines) has kept the letters inside {...} since
before T408 was logged, so logged and committed loaders are the same.

Set order: no value here depends on it. The reviewed code adds floating-point terms in set order,
which did not move any printed digit in the replay.

### Unstated steps

None of these is in the report or the rows. unstated.csv gives each one's effect alone, switching
it back to the plan's reading.

| Step | Reviewed convention | Effect of the plan's reading |
|---|---|---|
| Bin weights | Both sides' words over all words; one-sided bins stay in the total | Large. Last-line p: ZL A .050 to .988, ZL B .006 to .194, IT B .048 to .731 |
| Word unit | Glyphs, with cth ckh cph cfh ch sh as one | Last-line p: ZL B .006 to .028, IT B .048 to .128 |
| Odd words | A word with anything but a-z is dropped | Last-line p: ZL A .050 to .014. Latin first-line p .242 to 1.000 |
| Splits | `.`, `,` and `<->` split; `<~>` joins | Latin first-line p .242 to .004 |
| Pages without `$L` | Dropped | Latin paragraphs 600 to 614 |
| Paragraph start | `<%>` or any `@` locus | IT B 400 to 399 |
| Latin folding | Accents off, j to i, w to uu, k to c | No change |
| Length bins | Capped at 10 | Under .001 in JS |
| Planted pool | First 300 types in sorted order | Planted last-line JS .4050 to .4032 |
| Paragraphs left out | Last line with no inner word (stated only in the script) | Not switched |
| First-row null | Random middle lines, as for the last row (stated only in the script) | Not switched |
| Observed first line | One subsample | Sets the failing row |
| Seeds | 408 in one stream, planted 405 (not fixed by the plan) | Latin first-line p .242 own, .072 replayed |

### The planted control

The "300-type pool from the last 10,000 words" is not a draw. It is the first 300 of the 2,556
types in sorted order, all starting with a or b (scripts/t408_last_lines_sized.py:46). The gate
still passes with 300 types drawn at random (p .002).

### Text slips

1. scripts/t405_last_lines.py:8 says the pool types are "drawn from" the last 10,000 words. Line
   60 takes the first 300 in sorted order, and scripts/t408_last_lines_sized.py:46 does the same.
2. results/t408/t408.md:3 does not say that paragraphs whose last line has no inner word are left
   out, or that the first-line null uses middle lines.
