# T1378: recount of T218

**Verdict: supported.** All 15 Latin, A and B values pass, the bar is 1.5 and the call is supported. No check fails.

## Numbers

Recount at seed 1378 under the reviewed code's conventions. Replay is the reviewed seed (2).

| Value | T218 | Recount | Tolerance | Replay |
|---|---:|---:|---:|---:|
| Latin word excess | 0.111 | 0.10967 | 0.01753 | 0.11088 |
| Latin stem excess | 0.099 | 0.09650 | 0.01719 | 0.09894 |
| Latin stem ratio | 0.89 | 0.87992 | 0.07427 | 0.89233 |
| Latin last-off excess | 0.096 | 0.09771 | 0.02037 | 0.09649 |
| Latin last-off ratio | 0.87 | 0.89098 | 0.09996 | 0.87026 |
| A word excess | 0.057 | 0.05664 | 0.01030 | 0.05681 |
| A stem excess | 0.123 | 0.11731 | 0.02026 | 0.12292 |
| A stem ratio | 2.16 | 2.07117 | 0.41275 | 2.16385 |
| A last-off excess | 0.093 | 0.09090 | 0.01430 | 0.09255 |
| A last-off ratio | 1.63 | 1.60487 | 0.20922 | 1.62913 |
| B word excess | 0.078 | 0.08158 | 0.01195 | 0.07802 |
| B stem excess | 0.144 | 0.14232 | 0.02375 | 0.14436 |
| B stem ratio | 1.85 | 1.74465 | 0.18612 | 1.85027 |
| B last-off excess | 0.106 | 0.10580 | 0.01851 | 0.10628 |
| B last-off ratio | 1.36 | 1.29695 | 0.13282 | 1.36214 |

## Loader

The committed loader (letters inside `{...}` kept) prints all 15 values exactly at seed 2, so it judges. The loader that deletes those letters prints only 2 of 15 the same (replay.csv). Its values also pass every tolerance at seed 1378 (checks.csv).

## Blind pass

The blind pass (scripts/t1378_blind.py, blind.txt) was pushed before any T218 code was read. It gave stem ratios Latin 0.91, A 1.98, B 1.81 and last-off ratios Latin 0.91, A 1.70, B 1.31. The call is the same.

## Unstated steps

unstated.csv switches each step alone to its other reading at seed 2. These steps are not in the report or task row: braces, the Latin text and its line layout, unreadable words, markup tags, one-glyph words, the glyph unit, the loci, and the seed. The 5 shuffles per sample are also unstated.

The glyph unit matters most. With one EVA letter per glyph the A stem ratio is 1.518, just over the bar of 1.5, against 2.16. That value is outside the tolerance for A's 2.16. The reviewed convention counts ch, sh and the benched gallows as one glyph, and judges here. The other steps move no stem ratio by more than 0.18.

## Out of scope

The model 3, no-plaintext and Timm rows are taken as printed. They are marked `not run` in checks.csv.

## Text slips

None found in the T218 section of results/t217_218.md, its task row or F216.

## What ran

Python 3.14.7 standard library, one process at `nice -n 10`, from the repository root. Data: ~/Source/voynich-log/dl (ivtff/ZL3b-n.txt, bible/Latin.xml).

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1378_blind.py > results/t1378/blind.txt` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1378_recount.py results/t1378` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1378_recount.py <scratch>` | 0 |
| `cmp` of blind.txt, recount.txt, checks.csv, replay.csv and unstated.csv against a second run | 0 |
