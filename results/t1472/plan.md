# T1472 plan: T421c's IT2a B power gate across hash seeds

Written before any run of the reviewed scripts. Replay and seed sweep, not an independent recount.
Nothing is read or decoded.

**Hypothesis:** Run unchanged under PYTHONHASHSEED 0 to 9, T421c's committed code (t421c_stroke_halves.py and t421c2_power_check.py) gives IT2a B power at s = .15 of at least .80 in 6 or more of the 10 seeds, so T421c's control-failed B call (F472: power .78, recheck .74) depends on set order, and with the gate passing in both transcriptions B reads held across the page by T421c's frozen rule; T1459 (#1062) found the gate passing on independent repetition (41/50 with the shift fixed at .15, 174/200 on recheck, against the logged 39/50 and 148/200) and that set order moves the i page permutations and signs

**Rule (fixed before running):** Replay and seed sweep, Python standard library only; measure, do not decode. Run T421c's two committed scripts unchanged with python3.14 -I -B after exporting PYTHONHASHSEED, for seeds 0 to 9 (python -I ignores the variable, so pass it with env PYTHONHASHSEED=K python3.14 -B -s -E is not enough either: check with a one-line print of hash('ab') under each setting that the seed takes effect, and use the form that does). Per seed, report the calibrated shift, IT2a and ZL B power over 50 draws, the 200-draw recheck, the gate, X and z in ZL and IT2a B, and the B call by the rule the report states. The prediction holds if power is at least .80 in 6 or more seeds and B reads held in every seed whose gates pass; it fails if 4 or fewer seeds pass; 5 is undecided. Exploratory, labeled as such: the same sweep for A. Two runs of one seed byte-identical.

## How the rule is run

The rule's `python3.14 -I -B` ignores PYTHONHASHSEED, so by the rule's own instruction the form that
takes effect is used: `env PYTHONHASHSEED=K python3.14 -B -s`. Check, `print(hash('ab'))`:

| Form | Value, twice or across seeds | Seed takes effect |
|---|---|---|
| `-B -s`, seed 0 | 6148830537548944441, 6148830537548944441 | yes, stable |
| `-B -s`, seeds 1 and 2 | -5163905947448004250, 7091452000367121757 | yes, differs |
| `-I -B`, seed 0 | 3513697574800678883, -1737954720458506344 | no |
| `-E -B -s`, seed 0 | 2755675406343923606, 4412290959956547014 | no |

Interpreter: CPython 3.14.7 (the `python3.14` first on PATH). One process at nice -n 10.

## Commands

From the worktree root, one seed at a time:

```sh
for K in 0 1 2 3 4 5 6 7 8 9; do sh scripts/t1472_run.sh $K results/t1472/seed$K; done
sh scripts/t1472_run.sh 0 results/t1472/seed0_rerun
diff -r results/t1472/seed0 results/t1472/seed0_rerun
python3.14 -B -s scripts/t1472_collect.py
```

`t1472_run.sh` runs, per seed, the two committed scripts unchanged:

```sh
env PYTHONHASHSEED=K nice -n 10 python3.14 -B -s scripts/t421c_stroke_halves.py \
    ~/Source/voynich-research dl/bible dl dl results/t1472/seedK/t421c.md
env PYTHONHASHSEED=K nice -n 10 python3.14 -B -s scripts/t421c2_power_check.py \
    ~/Source/voynich-research dl/bible dl dl results/t1472/seedK/t421c2.md
```

Inputs (under `~/Source/voynich-research/voynich_20261028/data/`, commit 816e49d8):

| File | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| IT2a-n.txt | 7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5 |

If one full seed takes more than 15 minutes, stop after that seed and report the time.

## Reading fixed here

A seed passes when IT2a B's positive share over 50 draws is at least .80. A seed's gates pass when
T421c's table shows pass for both ZL B and IT2a B. The B call is the one on T421c's verdict line.
The calibrated shift may differ by seed and is taken as the script selects it.
