# T1418: recount of T093

**Verdict: supported.** Under the reviewed code's conventions every deciding value matches, and
D > 2 follows. The full-precision D and agreement in the report match to every digit.

| Value | T093 | Recount |
|---|---:|---:|
| Voynich pages | 190 | 190 |
| Ashman's D | 3.1362629805571256 | 3.1362629805571256 |
| Agreement | 0.9842105263157894 | 0.9842105263157894 (187/190) |

The committed loader keeps braced letters. That is also the loader T093 logged under: the change
is T155 (F152), which comes before T093 (F153). With braced letters deleted, D is 3.07.

The Latin and Italian controls are out of scope and were taken as printed. No value is
draw-based, so no 4-SE tolerance applies.

## The blind pass did not reproduce

| Reading | Pages | D | Agreement |
|---|---:|---:|---:|
| Blind, braced letters kept | 192 | 3.10 | 189/192 |
| Blind, braced letters deleted | 192 | 3.05 | 188/192 |
| Reviewed conventions | 190 | 3.14 | 187/190 |

The blind pass fails the page count and D. The bimodal call and the 98% hold in every reading
tried. The match depends on two conventions that the report and task row do not state:
paragraph text only, and dropping words that hold an apostrophe.

## Unstated steps

`unstated.csv` lists each one. Its effect columns change that step alone from the reviewed
conventions. These rows were computed after the blind pass and do not decide.

## What ran

`IVTFF` stands for `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` (SHA-256 in `plan.md`; the same
bytes as the copy the reviewed code reads). Each ran under `nice -n 10`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1418_recount.py IVTFF results/t1418/blind` | 0 |
| `python3.14 -I -B scripts/t1418_check.py IVTFF results/t1418` | 0 |

Both were run again into `<scratch>`; every CSV and the printed output were byte-identical.
The reviewed script was read, not run.

## Files

- `plan.md`: committed before any count
- `blind/`: the first pass
- `checks.csv`: one row per value; no deciding row fails
- `variants.csv`, `pages.csv`, `vocab.csv`, `run.log`

## Text slips

None found in the T093 section, its task row or F153.
