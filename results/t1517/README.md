# T1517: recount of T176 (cross-space link by hand)

## Verdict: supported, with a caveat on the hand-specific call

Under the frozen plan all 15 deciding rows pass (checks.csv). T176's pair counts, mean excesses,
range ends and range overlaps follow from its rule once the unstated steps take the code's
convention. No row fails.

| Group | Pairs | T176 excess (range) | Recount, own draws |
|---|---:|---|---|
| A hand 1 | 8,970 | +0.137 (0.134 to 0.142) | +0.137 (0.133 to 0.141) |
| B hand 2 | 8,970 | +0.261 (0.256 to 0.268) | +0.261 (0.256 to 0.265) |
| B hand 3 | 8,970 | +0.246 (0.241 to 0.252) | +0.247 (0.242 to 0.252) |

**Caveat.** T176's row says "40 bootstrap draws". The code does not bootstrap: each draw is a new
within-page shuffle and a sample of 8,970 pairs without replacement (scripts/t170_176.py:169-177).
For A, whose whole set is 8,970 pairs, the range is shuffle noise only. For B it is shuffle noise
plus the choice of which 6 to 8% of pairs to leave out. Resampling with replacement makes the two
B ranges overlap:

| Draw | B hand 2 | B hand 3 | Overlap |
|---|---|---|---|
| without replacement (code) | 0.256 to 0.265 | 0.242 to 0.252 | no |
| pairs with replacement | 0.244 to 0.277 | 0.228 to 0.260 | yes |
| pages with replacement | 0.252 to 0.295 | 0.244 to 0.280 | yes |

The plan, committed before any count, marked only the draw count as stated and gave the resampling
scheme to the code's convention, so the verdict is supported. If "bootstrap" is instead read as a
stated step, the B call does not follow and the verdict would be refuted. The A to B gap holds in
all three rows. "Hand 2 above hand 3" should not be relied on.

## Unstated steps

unstated.csv gives each step, the alternative, the values and the effect. The code's conventions:

1. ZL3b-n.txt, paragraph lines only.
2. Letters inside {...} kept (the loader as committed; T155 came before T176).
3. A comma is a space; `<->` is a space.
4. A word that is not all a-z is dropped and its neighbors become a pair.
5. ch, sh and benched gallows are one glyph.
6. Pages named like f1r only; fRos is left out.
7. Groups need 1,500 pairs; the sample size is the smallest group's pair count.
8. Each draw: every page shuffled once, then pairs sampled without replacement, same positions in
   the real and shuffled lists.
9. The value is the mean of 40 draws and the range is the 2nd and 39th of them.

Steps 3 (comma), 4, 5 and 8 change the numbers or a call. Only the changes to steps 4, 5 and 8 make
the B ranges overlap.

With the old loader (braces deleted) the sample is 9,004 pairs, not 8,970, so T176 did not run
with it. Its values are 0.135, 0.261 and 0.247.

## Blind pass

Committed before the code was read. The natural readings differed in two places: a pair was
broken at an unreadable word (8,949 pairs), and pages were resampled with replacement. blind_checks.csv
has 6 of 15 passing. The B ranges overlapped (0.254 to 0.299 and 0.244 to 0.286).

## Exploratory, after the results

- Replay: T176's own `t176` function prints all 7 non-blank lines of its report section exactly.
- 200 other seed blocks under the code's draw: the B ranges separate in 195 and overlap in 5
  (gap -0.0035 to +0.0064).
- 50 seed blocks with pairs drawn with replacement: the B ranges separate in none.
- The toggles in unstated.csv.

## Runs

Python 3.14 standard library, one process at nice 10. All exit codes 0.

    python3 -I -B scripts/t1517_blind.py <data>/ZL3b-n.txt                 # twice, identical
    env PYTHONHASHSEED=K python3.14 -B -s scripts/t1517_recount.py <data>/ZL3b-n.txt <out>
    python3.14 -B -s scripts/t1517_replay.py <voynich-research> <dl> <data>/ZL3b-n.txt results/t1517

The recount ran as run_0 and run_1 (K = 0, 1), identical. After the replay needed the script to be
importable (a `__main__` guard), it was run again for K = 0 to 4, all identical to run_0.
<data> is ~/Source/voynich-log/dl/ivtff. Its ZL3b-n.txt has the same SHA-256 as the copy T176 read.
One earlier run of the recount stopped in a toggle (sample larger than population) and was fixed
before any output was committed.

Read before the blind pass: the files listed in plan.md, including the two-line docstring of
scripts/t170_176.py, which states no rule.

## Text slips

- tasks.csv:177 (T176) says "40 bootstrap draws". The draws are not bootstrap draws
  (scripts/t170_176.py:170-176).
- results/t170_176.md:78 heads the column "95% range" and nowhere says it is the spread over
  shuffles and subsamples, not a sampling interval.
- findings.csv:179 (F178) reads the B ranges as showing a stronger link for hand 2 than hand 3.
  Those ranges do not measure sampling uncertainty.
