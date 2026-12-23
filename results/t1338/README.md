# T1338: recount of T327

## Verdict: refuted by the fixed rule, on 4 of 176 deciding values

All 4 are draw-based. Every observed count matches under the reviewed code's conventions, and so
do all deciding MI z, z, O/E and expected values except one subsample end. F325's findings on the
junction, the line break and line openings keep their direction and size (but see slip 2).

Failing deciding values (checks.csv):

| Where | Value | T327 | Recount | Note |
|---|---|---|---|---|
| results/t327.md:82 | A n->o odd cell | odd, z 4.9 | not odd, z 3.96 | z within tolerance |
| results/t327.md:95 | A l->q odd cell | odd, z -4.0 | not odd, z -3.90 | z within tolerance |
| results/t327.md:104 | A opening q->ch odd cell | odd, z 4.3 | not odd, z 3.67 | z within tolerance |
| findings.csv:326 | A subsample maximum | 17.0 | 10.3 (tol 6.0) | no committed code |

The plan made "odd in the language where T327 lists it" deciding. That is a threshold at
|z| = 4 and not a value with a tolerance, which proved too strict a criterion for cells at the
threshold. It stands as a failure. All three pairs are still odd in A or B as F325 names them,
except that A's three calls depend on the random draws.

The subsample reference has no script and no row in T327's report, so there is no reviewed
convention to apply. It was judged under the reading fixed in plan.md.

## Deciding values that match

| Value | T327 A | Recount A | T327 B | Recount B |
|---|---:|---:|---:|---:|
| junction MI z | 33.3 | 35.8 | 102.2 | 103.9 |
| junction same O/E | .73 | .73 | .80 | .80 |
| junction same z | -6.8 | -7.7 | -6.8 | -7.4 |
| line-break MI z | -1.3 | -1.3 | 0.8 | 0.86 |
| subsample minimum | 10.1 | 7.1 | 28.1 | 23.4 |
| subsample maximum | 17.0 | 10.3 (fail) | 35.8 | 30.9 |
| line-opening MI z | 15.3 | 14.8 | 11.6 | 11.4 |
| line-opening same O/E | .48 | .48 | .77 | .77 |

The tolerance on a large z is wide (B junction MI z: 29), since it follows the SE of a z from
200 draws.

## Exploratory (after the results; exploratory.txt)

- Over ten seeds the three A cells are odd in 6, 4 and 3 of 10 (mean z 4.06, -3.91, 3.89).
- A subsample shuffled only among its own pairs, within the whole paragraph, gives 10.4-17.9
  (A) and 25.0-36.5 (B), close to F325's 10.1-17.0 and 28.1-35.8.

## Other numbers

740 of 763 non-deciding values match. The 23 failures (checks.csv):

- 6 cells listed by T327 are not odd here, and 8 odd here are not listed. All are at the
  threshold.
- The odd-cell totals: A 33 against 35, B 93 against 92.
- 3 of F325's conditional z's and its 4 numbers after the slash.

## Runs

From the worktree root, one process, each exit 0:

    nice -n 10 python3.14 -I -B scripts/t1338_recount.py results/t1338/recount.json
    nice -n 10 python3.14 -I -B scripts/t1338_checks.py results/t1338/recount.json results/t1338/checks.csv
    nice -n 10 python3.14 -I -B scripts/t1338_exploratory.py results/t1338/exploratory.txt

A second recount and check run are byte-identical (cmp). `t1338_recount.py OUT.json STEP ...`
takes the blind reading of a step (drawing, paragraph, rosettes, rank, sd, selfpair, selfline,
nwcap) and gave the effects in unstated.csv.

The blind first pass is first_pass.json, from the script as committed with it.
Besides those steps it lacked the MI for words per line and the conditional MI. With every
step read the blind way, 169 of 176 deciding values pass.

## Unstated steps

See unstated.csv.

## Text slips

1. findings.csv:326 (F325): "A o 4/55.9, q 2/36.6; B q 21/77.3, d 36/80.9". The observed
   counts match. The second numbers match no null in T327 (A o 28.8, q 15.6; B q 52.6) or
   T325 (46.3, 27.8, 60.4). No source found.
2. findings.csv:326, rule (3): "avoid repeating the opening above for every common glyph".
   Not so for s: A 12 observed against 9.6 expected, B 50 against 49.6.
3. findings.csv:326: the subsample ranges and conditional z's have no committed script.
4. results/t327.md:3 does not say that same-rank pairs start at the second word
   (scripts/t327_oddity_screen2.py:27), that <~> joins words, or that fRos is left out
   (scripts/t130_133.py:13-19).
5. tasks.csv:326 (T325 row) says "no self pairs". For end -> next line start the code compares
   word ids (scripts/t325_oddity_screen.py:90), so a line can draw its own first word.

## Disclosure

The T325 task row was read before the counts, since T327's row says "As T325".
