# T1268: recount of T558 (issue #871)

## Verdict: supported

Under the reviewed code's conventions, all 144 deciding values and all 233 other values in `checks.csv`
pass. There is no failing case. This rests on conventions that T558's three files do not state; one of
them, the common-word threshold, changes the result.

| Section B | T558 ZL3b | Recount ZL3b | T558 IT2a | Recount IT2a |
|---|---:|---:|---:|---:|
| Split words | 475 | 475 | 388 | 388 |
| Share at 3\|5 | 15.5% | 15.5% | 17.7% | 17.7% |
| p_max | .0001 | .0001 | .0001 | .0001 |
| Random joins at 3\|5 | 18.5% | 18.5% | 22.1% | 22.1% |

IT2a A: 3|5 on top at 12.2%, p_max .845 (T558 .8395, within tolerance). Shared split words in B: 288.
IT2a B null median 9.28% and 99th percentile 12.11% (T558 9.3% and 12.4%, within tolerance).

## The blind pass did not reproduce it

The first pass (`recount.json`, committed before any T558 or T540 code was opened) read "common" as seen
at least twice and applied v4j's push-right. Its regular shares and regular one-off counts matched (848 and
1178 in IT2a), but its splits did not.

| Section B, blind pass | ZL3b | IT2a |
|---|---:|---:|
| Split words | 738 | 689 |
| Top boundary | 4\|5, 14.0% | 3\|5, 10.9% |
| p_max | .0001 | .069 |

On that reading T558's own rule would give "undecided" for IT2a, and ZL3b's top boundary would not be 3|5.
The reviewed code takes common as seen at least 5 times (`t540_split_slots.py`, `analyze`). The other
steps change no headline value (`unstated.csv`).

## What ran

Python 3 standard library, one process, `nice -n 10`, on the Mac (the issue names surface-laptop-4). Every
script ran twice with exit code 0, and `cmp` found each output identical between the runs.

    python3 -I scripts/t1268_count.py results/t1268/recount.json     # blind first pass, exit 0
    python3 -I scripts/t1268_recount.py results/t1268/second         # reviewed conventions, exit 0
    python3 -I scripts/t1268_checks.py results/t1268                 # checks.csv, unstated.csv, exit 0

`t1268_recount.py` is my own code following the reviewed conventions. It imports nothing from the
repository. No T558 or T540 script was run.

## Departures and limits

- The first run of the checks script marked two premise "difference" rows as failing
  (`t558.md:15` and `t558.md:18`). The script subtracted rounded shares; `plan.md` says to round my value,
  which is the unrounded difference. I fixed the script. No tolerance changed.
- Before the first pass I read the v4j source for the slot grammar, and a `findings.csv` search showed me
  rows F582, F590, F596, F608, F613 and F621.
- The reviewed conventions came from `t558_it2a_split.py`, `t540_split_slots.py`, `t463_slots.py`,
  `t529_irregular_splits.py`, `t130_133.py` and `vx.py`, read after the first pass was pushed.
- The planted controls were not in the blind pass. The second pass reproduces them with T540's seeds.
- This recounts the numbers. It does not test whether the random-cut null is the right null: random joins
  of common words put more at 3|5 than the split words do.

## Text slips

- `results/t558/plan.md:25-26`: "IT2a has about 2,000 more tokens (37,045 vs 35,031 split points)". T558's
  own premise table (`t558.md:13-17`) gives IT2a fewer paragraph tokens than ZL3b (33,878 vs 34,190).
  Over all loci I count 37,044 in IT2a and 38,262 in ZL3b. I could not reproduce 35,031 or the 2,697
  uncertain spaces (I count 2,748 commas over all loci, 2,463 in paragraphs). "About 110 fewer `?` words"
  is close (107).
- `results/t558/plan.md:79`: announces the top 12 boundaries of IT2a B against ZL3b B. `t558.md` prints
  the union of each text's top 8.
- F631 (`findings.csv`): random joins fall at 3|5 "just as often". They fall there more often (22.1% vs
  17.7% in IT2a, 18.5% vs 15.5% in ZL3b).
- F631: "A stays at chance (12.2%, p .84)". The .84 is the p of A's largest share. The p of 3|5 itself in
  A is .0001 (`t558.md:82`). F1156 already notes this.
