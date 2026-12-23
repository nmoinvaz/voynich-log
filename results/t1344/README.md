# T1344: recount of T689 (items 1 and 3 by hand)

**Verdict: supported.** 226 of 226 compared values pass, 90 of 90 deciding ones, and the calls follow.

## What matched

| Cell | ZL3b gain | ZL3b z | IT2a gain | IT2a z |
|---|---:|---:|---:|---:|
| hand 1 (A) | +.547 | 6.67 | +.413 | 5.29 |
| hand 2 (B) | +.176 | 7.61 | +.223 | 7.58 |
| hand 3 (B) | +.740 | 8.64 | +.868 | 7.22 |

- Draws positive for item 1: 20, 18, 17 (ZL3b) and 18, 18, 19 (IT2a). Item 3: 20 of 20 in all six cells.
- Hand 2's item 1 is below every size-matched draw in both readings.
- ZL3b hand 2 without quire M (20 of 46 pages): +.61; dropping any other quire: +.08 to +.26.
- Cell page, word, line and pair counts, pooled values and exploratory calls (item 1 mixed, item 3 shared) match.
- The rule-level call follows: the T219, T225 and T333-T335 task rows hold generated-text controls only, no plant
  into the Voynich text, so both items are descriptive under T689's rule.

The blind pass, committed before any T689 or T678 code or .json was opened, matches T689's .json to 1e-9 on all
722 values compared (exact.txt). No second pass was needed.

## Independence

T689's plan defines both statistics by reference ("T389's, unchanged"). Before the counts I therefore read the
code and reports of the earlier method tasks (T219, T225, T325, T335, T389, T414) and the T668 hand loader.
The recount is separate code and imports none of it, but it is not independent of those definitions.

## Commands

From the worktree, each with exit code 0:

    nice -n 10 python3.14 -I -B scripts/t1344_recount.py results/t1344/blind
    nice -n 10 python3.14 -I -B scripts/t1344_recount.py <scratch>/run2
    cmp results/t1344/blind/<name>.json <scratch>/run2/<name>.json     # counts cells draws loqo se
    python3.14 -I -B scripts/t1344_check.py results/t1344/blind results/t1344/checks.csv
    python3.14 -I -B scripts/t1344_exact.py results/t1344/blind > results/t1344/exact.txt

T689's own scripts were read, not run.

## Unstated steps

See unstated.csv. Every blind reading is the one the reviewed code uses.

## Limits

- The tolerances turned out not to matter, since the same seeds give the same values. Agreement shows the numbers
  follow from the method, not that they are stable across seeds. Over 20 other seeds the SD of a cell's gain
  is about .02 to .08, and of its z about .4 to .6 (blind/se.json).
- Hand 3's item 1 passes its bar in 17 of 20 ZL3b draws, one above T689's gate of 16.
- T689's results sit in one commit (ace6d081), so git cannot show that its plan preceded the per-hand values.
  The plan hash matches plan.sha256, and frozen_at.txt is earlier than the first score in done.txt.

## Text slips

- findings.csv:799 (F798): "fixture and every-page-hand-1 mutation fail as they should". The fixture passes and
  the mutation makes it fail.
- findings.csv:799 (F798): "+.61 without quire M ... +.08 to +.26 with it" is ZL3b only and does not say so.
  IT2a gives +.90 and +.14 to +.23.
- results/t689/plan.md:35: "hands 2, 3 and 5 are B", but hand 3 also has two A pages (plan.md:42).
- results/t689/plan.md:46: cells under the floor "get no call", but t689.md:10-11 and 20-21 (and the IT2a
  tables) print Positive yes or no for them.
