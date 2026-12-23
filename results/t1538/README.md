# T1538: recount of T560

## Verdict

**Refuted, narrowly.** T560's row and report say "all label loci outside rings". ZL has 731 of
them, and T560 counted 730. The reviewed locus regex (`scripts/t495_decan_arcs.py:8`) does not
accept the `/` marker, so it never reads `fRos.110` (`dl/ivtff/ZL3b-n.txt:5388`). R1-ALL has 551
labels, not 550.

The power test and the call reproduce. With that locus dropped, every deciding value matches. With
it kept, only the counts fail. No arm reaches .90 either way.

If the regex counts as part of the loader of the day, D1 to D7 all pass and the verdict is
supported. I did not take that reading: the row states which loci are in, so it is not an unstated
step.

| Row | Deciding value | Loader as logged | Locus kept, as the row says |
|---|---|---|---|
| D1 | 1028 label loci, 298 in rings, 730 outside, 32 rings | 4 of 4 | **1029, 298, 731, 32** |
| D2 | 54-arm table and the 20 arms with 150+ labels | 55 of 55 | **37 of 55** |
| D3 | R1-ALL power and false alarms | 5 of 5 | 5 of 5 |
| D4 | no arm reaches .90 at +0.5 total | pass | pass |
| D5 | all 20 arms reach .90 at +0.5 per step | pass, lowest 1.000 | pass, lowest 1.000 |
| D6 | R1-ALL is the best arm | pass | not run |
| D7 | call is untestable | pass | pass |

`checks.csv` has each failing row with its `file:line`. The other screen and full cells all match.

## R1-ALL power

| Row | T560 | Mine, as logged | Mine, locus kept |
|---|---|---|---|
| full, +0.5 total | .438 | .360 | .405 |
| full, +1 total | .978 | .973 | .980 |
| full, +0.5 per step | 1.000 | 1.000 | 1.000 |
| full, unplanted | .010 | .003 | .010 |
| confirm, +0.5 total | .390 | .373 | .390 |
| confirm, unplanted | .005 | .010 | .005 |

The tolerance on a power near .4 at 400 files is .14, so a gap under that would not be seen.

## Plant size

The task row fixes +0.5 glyph per position step. T560 used +0.5 in total over the run and reported
the per-step row beside it.

Whether that choice came before the power was seen **cannot be checked**. Commit `d6a85225` adds
the plan, the script and every result at once. The plan says only that it was written before any
length statistic on the manuscript, which does not cover synthetic power. It does cite T542's .08
at +0.5, so low power at that size was expected.

Under the row's own wording the control passes, and the row would then have had the manuscript
scored. The ring-sized reading is what makes the call untestable. F633 already says so.

## Other disagreements

- The row ignores interruptions by other locus types. Run rule R1 breaks on them, and R1-ALL is the
  headline arm. T560's plan says the row's rule is R2 to R6. The best of those in T560's full run is
  R3-ALL at .367, so the call is unchanged.
- Which of the four `ALL` arms is best is within noise. My full run has R1 .360, R2 .345, R3 .320
  and R4 .320.
- F633's "every arm passes" per step was measured on 6 arms and a confirm row. All 20 pass here.
- The false-alarm control can only fail by chance. An unplanted permutation test at p < .01 with
  2000 draws has an exact rate of 20/2001. Screen values up to .033 are noise.

## Unstated steps

Taken from the reviewed code after the counts were pushed. Full table with effects: `unstated.csv`.

| n | Step | Convention |
|---|---|---|
| 1 | locus markers | `@ + = * & ~` read, `/` not (conflicts with the stated rule) |
| 2 | ring | same type on a page, L runs split at `@`; 4+ loci, all clocked, L or R |
| 3 | cleaning | `[a:b]` to `a`, `<->` splits, braced letters kept, split on `.` and `,` |
| 4 | unreadable | any non a-z word; keeps its position, left out of the statistic |
| 5 | glyphs | `cth ckh cph cfh ch sh` are one glyph each |
| 6 | ring locus in a run | R1 breaks; R2 to R6 skip |
| 7 | scored runs | 3+ readable labels |
| 8 | weights | readable labels per run; a constant run adds 0 and stays in the denominator |
| 9 | plant | rank over all n labels; lose c = amount x (1 - rank/(n-1)); keep 1 glyph |
| 10 | per step | amount 0.5 x (n - 1) |
| 11 | synthetic file | readable labels permuted within the run |
| 12 | p | (1 + hits) / (draws + 1), two-sided, ties within 1e-12 count |
| 13 | power-tested | 150+ labels |
| 14 | draws | screen 150 files x 1000; full and confirm 400 x 2000 |
| 15 | arm choice | top 6 of screen; best with false alarms <= .02, ties to more labels |

## How independent

- The counts were written from the report, rows and F633, and pushed (`2a916aa0`) before any T560,
  T542 or T527 script was opened. The blind count was 1029 and missed 18 arm rows.
- The ring parse was not blind: my note from an earlier recount states the ring definition. It grouped
  by type only, and after reading the code I added the `@` split. No count changed.
- T560 imports T542, T527, `t495_decan_arcs`, `t459_hands` and `vx`. I had read `vx.py` before. None
  of `coords.py`, `fold.py`, the T405, T119 or T056 code is in that chain.
- The power code is mine: stdlib, own draws, one process below normal priority. It imports no
  reviewed code.
- One difference in method: each power row shares one pool of permutations across its files. T560
  drew new ones per file. Given the pool the files are still independent.

## Run

From the worktree root, with `ZL` set to `ZL3b-n.txt`:

    python -I -B scripts/t1538_counts.py ZL results/t560/counts.md results/t1538/logged keep all_clocked /
    python -I -B scripts/t1538_counts.py ZL results/t560/counts.md results/t1538/stated keep all_clocked
    python -I -B scripts/t1538_power.py ZL results/t1538/run
    python -I -B scripts/t1538_compare.py ZL results/t1538/run results/t1538

The power run took 26 and 32 minutes, and both wrote the same bytes. Counts and checks are also the
same across hash seeds 0 to 4. A tampered power value fails D3, D4 and D7.

`blind*/` hold the counts pushed before the code was read, with the three toggles that located the
gap.
