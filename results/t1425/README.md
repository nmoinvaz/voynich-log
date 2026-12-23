# T1425: recount of T124

## Verdict: refuted

The report and T124's row state the measure as last-vs-middle position. With first words left
out of "middle", A's share is 0.14% against the logged 0.08%, and B's is 0.13% against 0.14%.
The reviewed code compares the last word with every other word, first words included.

The call does not change. A and B stay far under a quarter of Macer's 1.33%.

With first words counted in "middle", all deciding values match exactly, under either loader.
The verdict rests on reading "middle" as a stated step, so the code's convention does not
replace it. plan.md fixed that meaning before any count.

| Deciding row | T124 | Last vs middle | Last vs all others |
|---|---:|---:|---:|
| lines A | 1557 | 1557 | 1557 |
| share A, % | 0.08 | **0.14** | 0.08 |
| lines B | 2467 | 2467 | 2467 |
| share B, % | 0.14 | **0.13** | 0.14 |
| call | unlike | unlike | unlike |

Both columns use the reviewed code's other conventions and the loader as logged (letters inside
`{...}` deleted). The committed loader gives 1557 / 2466 lines and 0.0767% / 0.1413%. With
first words left in, it prints the logged shares and one fewer B line.

Macer, Dante and both Latin cuts were not recounted.

## Unit

The issue names glyph units. The report and row name none. The reviewed code uses glyph units.
In EVA letters the logged reader gives 0.128% and 0.274%, and the call still holds.

## Blind pass

blind.csv was pushed before the T124 code was opened. It gave 1515 / 2449 lines and
0.130% / 0.148%. The gaps come from the steps in unstated.csv and from first words.

## Exploratory

Run after seeing results. explore.csv tries 32 mixes of braces, unit, `<~>`, unreadable words
and length cap, all with first words left out. None gives both 0.08 and 0.14.

## What ran

From the repository root, each under `nice -n 10 python3.14 -I -B`. All exit 0.

```sh
D=~/Source/voynich-log/dl/ivtff/ZL3b-n.txt
python3.14 -I -B scripts/t1425_recount.py $D    # blind.csv
python3.14 -I -B scripts/t1425_reviewed.py $D   # reviewed.csv
python3.14 -I -B scripts/t1425_explore.py $D    # explore.csv
python3.14 -I -B scripts/t1425_compare.py results/t1425    # checks.csv
python3.14 -I -B scripts/t1425_committed.py ~/Source/voynich-research ~/Source/voynich-log/dl
```

The last one runs T124's committed function after the recount (committed.csv). Each script ran
twice with identical output. An earlier try at the last one failed on missing arguments.

ZL3b-n.txt SHA-256: `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.

T124 has no shuffle or p value, so no standard-error tolerance applied.

## Text slips

1. results/t123_126.md line 9: the heading says last-vs-middle. scripts/t123_126.py,
   `length_info`, compares the last word with all others.
2. tasks.csv line 125 (T124's row) says the same "last-vs-middle".
3. results/t123_126.md lines 11-18: "Lines" counts every line. The share uses only lines with
   three or more words (1514 A, 2439 B).
4. The same table's B count, 2467, is the old loader's. The committed loader gives 2466.
