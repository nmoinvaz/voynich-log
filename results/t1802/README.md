# T1802 · Three-reading consensus transcription

[Issue 1410](https://github.com/nmoinvaz/voynich-log/issues/1410) · [Plan](plan.md) · [Controls](control.csv) ·
[Checks](checks.csv) · [Counts](counts.csv) · [Replay hashes](replay.csv) · [Check 2 breakdown](check2_cause.csv)

**Built. Checks 1, 3 and 4 passed. Check 2 failed as written: 99.049% against a bar of 99.6%.**
The file is at `~/Source/voynich-log/dl/t1802_consensus/consensus.tsv`, outside the repository.
By the plan's rule a failed check marks it not fit for use until the coordinator decides on check 2.

## Checks

| Check | Value | Bar | Result |
|---|---:|---:|---|
| 1. All three readings agree: consensus equals them (loci) | 1,551 of 1,551 | 100% | passed |
| 2. ZL and IT2a same count and stream: equal word spans (slots) | 14,579 of 14,719, 99.049% | 99.6% | failed |
| 3. Five hash seeds, consensus and count files | 5 identical | all identical | passed |
| 4. Result files hold no locus line or consensus word of 4+ letters | 0 and 0 | 0 | passed |

## Check 2

The issue and the plan judge every locus where ZL and IT2a match in count and stream.
T847, which the 99.6% comes from, also required GC2a to give the same word count.
The two readings of the rule differ:

| Loci judged (paragraph, language A or B) | Loci | Affected | Slots | Unequal | Equal spans |
|---|---:|---:|---:|---:|---:|
| GC2a count also equal (T847's condition) | 1,254 | 3 | 9,239 | 14 | 99.848% |
| GC2a count differs | 542 | 27 | 4,628 | 126 | 97.277% |

The first row has T847's 3 affected lines and 14 slots. The second row is outside what T847 measured.
ZL and IT2a place their breaks differently far more often on lines where GC2a also counts differently.
Labels have no unequal span. The share with only a to z words is 14,552 of 14,692, the same 99.049%.
The loader is not at fault: every reading's word list is recovered exactly from the rows.
The bar was not changed. Under the narrower reading check 2 would pass.

## Controls

All passed before the build: 10 toy cases, 6 sets of 200 plants on ZL lines and 5,011 identical copies.
With the majority rule deliberately set to three readings (`--mutate`) the control fails (exit 1).

## Counts

5,012 loci: 2,838 aligned by word index and 2,174 by glyph span. 4,999 have all three readings, 7 two, 6 one.
36,127 words. 8,075 (22.4%) have some disagreement and 3,898 differ in spelling.
588 have no spelling that two readings give. These take ZL's (or the next reading's) and are flagged.

A space is `some` when two readings break there, or when the locus lacks a reading.
A break by one reading does not cut a word and is counted under inner breaks.
`doubtful` means a comma in any reading. On index-aligned loci a break is counted for each reading by word
index, even where the glyph positions differ.

| Section | Currier | Words | Any disagreement | No two agree | Space: all | some | doubtful | line end | Inner: some | doubtful |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| astronomical | none | 417 | 123 | 23 | 220 | 12 | 13 | 172 | 8 | 10 |
| biological | B | 6,441 | 1,233 | 50 | 5,072 | 62 | 446 | 861 | 111 | 243 |
| cosmological | B | 443 | 94 | 11 | 343 | 4 | 33 | 63 | 5 | 13 |
| cosmological | none | 292 | 98 | 13 | 194 | 7 | 23 | 68 | 5 | 7 |
| herbal | A | 7,975 | 1,664 | 151 | 6,135 | 63 | 522 | 1,255 | 130 | 297 |
| herbal | B | 3,469 | 737 | 54 | 2,859 | 27 | 205 | 378 | 37 | 96 |
| herbal | none | 47 | 11 | 0 | 37 | 0 | 3 | 7 | 1 | 1 |
| pharmaceutical | A | 2,619 | 771 | 96 | 1,902 | 56 | 202 | 459 | 91 | 105 |
| stars | A | 751 | 172 | 7 | 608 | 4 | 59 | 80 | 7 | 32 |
| stars | B | 10,961 | 2,491 | 109 | 8,922 | 115 | 840 | 1,084 | 155 | 784 |
| text only | A | 215 | 62 | 12 | 167 | 5 | 15 | 28 | 4 | 7 |
| text only | B | 2,138 | 464 | 28 | 1,718 | 11 | 152 | 257 | 23 | 56 |
| text only | none | 2 | 2 | 2 | 0 | 1 | 0 | 1 | 0 | 0 |
| zodiac | none | 357 | 153 | 32 | 36 | 1 | 21 | 299 | 11 | 9 |
| all | A | 11,560 | 2,669 | 266 | 8,812 | 128 | 798 | 1,822 | 232 | 441 |
| all | B | 23,452 | 5,019 | 252 | 18,914 | 219 | 1,676 | 2,643 | 331 | 1,192 |
| all | all | 36,127 | 8,075 | 588 | 28,213 | 368 | 2,534 | 5,012 | 588 | 1,660 |
| all | none | 1,115 | 387 | 70 | 487 | 21 | 60 | 547 | 25 | 27 |

## Commands

From the worktree root, with `DL=~/Source/voynich-log/dl`, each under `nice -n 10`.

| Command | Exit |
|---|---:|
| `env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1802_consensus.py control results/t1802/control.csv --dl $DL` | 0 |
| the same with `--mutate` | 1 |
| `python3.14 -B -s scripts/t1802_run.py run $DL` (builds under seeds 0 to 4) | 0 |
| `python3.14 -B -s scripts/t1802_cause.py $DL` | 0 |
| `python3.14 -B -s scripts/t1802_run.py scan $DL` | 0 |

## What the plan got wrong

Check 2's population is wider than the one its bar was measured on. Both values are above.
The breakdown was run after the failure was seen.
