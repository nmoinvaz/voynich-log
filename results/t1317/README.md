# T1317: independent recount of T410

**Verdict: refuted by the fixed rule, on one of 16 deciding values.** IT2a in-line space z is printed
as 28.0 and recounts as 30.3 (exact permutation value 30.8), outside the tolerance of 2.1. The cause is
that `scripts/t410_gap_split.py:34` draws the space-pair null 200 times, not the 1000 the task row
states. All pair counts, joined rates and gap-pair values match, so F434's reading is unchanged.

## Deciding rows

| Text, kind | Pairs | Joined | Excess: T410 / recount | z: T410 / recount (tol) | Exact z |
|---|---:|---:|---:|---:|---:|
| ZL gap | 732 = 732 | .0369 = .0369 | +.0142 / +.0142 | 2.9 / 2.82 (.27) | 2.89 |
| ZL space | 29435 = 29435 | .0614 = .0614 | +.0327 / +.0327 | 37.9 / 39.36 (2.81) | 39.38 |
| IT gap | 769 = 769 | .0338 = .0338 | +.0118 / +.0119 | 2.5 / 2.57 (.26) | 2.56 |
| IT space | 29086 = 29086 | .0434 = .0434 | +.0223 / +.0224 | 28.0 / **30.28 (2.10)** | 30.81 |

- IT space excess passes only with the half unit of the last printed digit (difference .000080, 3 SE
  .000070).
- A second seed gives z 2.77, 38.55, 2.69 and 30.57, so IT space fails there too.
- T410's rule on the recounted A+B rows gives undecided, as F434 has it (gap z 2.82 and 2.57, both
  between 2 and 3). The gap excess is .43 (ZL) and .53 (IT) of the space excess.

## The 200-draw reading (not deciding)

20 seeds of 200 draws each, space pairs:

| Text | T410 z | Lowest | Mean | Highest | Seeds within 3 SE of T410 |
|---|---:|---:|---:|---:|---:|
| ZL | 37.9 | 36.4 | 39.0 | 43.4 | 20 of 20 |
| IT | 28.0 | 27.8 | 30.8 | 33.0 | 19 of 20 |

The printed values are ordinary 200-draw samples, IT near the low end. The plan fixed 1000 draws, as the
task row states, before the reviewed code was read.

## Other rows (not deciding)

All 12 pair counts and 12 joined rates match. Two draw values in the A and B rows fail, both on space
pairs: IT A excess (+.0122 / +.0120, `results/t410/t410.md:20`) and IT B z (25.6 / 27.9,
`results/t410/t410.md:22`).

## Unstated steps

Each alternative is one step flipped from the adopted reading, on the four deciding rows
(`unstated.csv`). z here is the exact value.

| Step | Adopted from the reviewed code | Effect of the other reading |
|---|---|---|
| Pages | f<n>r/v with $L A or B | adding fRos: ZL space 29461 |
| `<~>` | removed, joining its neighbors | as space: ZL gap joined 28 (z 3.14), space 29429; as gap: ZL gap 738 |
| Unreadable word | skipped, neighbors pair, gap carries over | dropping the pair: ZL 725 / 29278, IT 757 / 29049 |
| Joining two words | as glyph sequences | as strings: IT space joined 1264, not 1263 |
| Gap null "per layout" | layout = Currier language | other groupings: gap z 2.23 to 2.99 (ZL), 2.26 to 2.69 (IT) |
| Space inside the text | stays in the word, which is then unreadable | none |
| Comma | splits words | joining: ZL space 26998, joined 953 |
| Vocabulary | the subset tested | all paragraph lines: ZL space joined 1816, IT 1274; gap z 2.83 (ZL), 2.45 (IT) |

Paragraph loci (P), `[a:b]` taking a, braces keeping their letters and a population SD were read the
same way blind and in the reviewed code.

## Disagreements

- The T410 task row says 1000 draws. The script uses 1000 for gap pairs and 200 for space pairs.
- T328's `lines`, which T410 imports, deletes `<~>` without leaving a word break, joining the words at
  all six marks in ZL3b (`dl/ivtff/ZL3b-n.txt:1416-1422`, f34r). The join is logged (F963, F974,
  F1110); its effect on T410 was not measured. With a break there, ZL gap z is 3.14 rather than 2.89
  (exact, exploratory), which crosses T410's threshold of 3 on ZL only. IT2a is unaffected, so T410's
  verdict stays undecided.

## How independent

- `plan.md` was pushed before any count, and the blind pass (`blind.csv`, commit d9d92c83) before any
  T410, T404 or T328 script or log was opened.
- Blind, the counts were 725 and 757 gap pairs, 29310 and 29049 space pairs, with z 2.9, 40.0, 2.8 and
  31.7. The rows above adopt the reviewed conventions afterwards, so their exact match is fitted, not
  a second confirmation.
- Known beforehand: my notes from an earlier recount describe T328's line reader, and ledger searches
  showed the T328 and T404 task rows. `plan.md` lists them.
- After the blind commit I read `t410_gap_split.py`, `lines` in `t328_gap_junction.py`, `vx.glyphs` and
  T410's two logs. None was imported or run.
- The Latin controls were not recounted.

## Run

```sh
python3 -I -B scripts/t1317_compare.py DL . results/t1317      # DL = the dl/ivtff folder; ~7 min
python3 -I -B scripts/t1317_recount.py DL OUT.csv --blind      # the blind pass
```

Python 3.10.0, standard library, one process, below-normal priority. Two runs exit 0 with
byte-identical `main.csv`, `checks.csv`, `seed2.csv`, `space200.csv`, `unstated.csv` and
`verdict.txt`. A planted change (one gap made a space, `dl/ivtff/ZL3b-n.txt:66`) moved gap pairs
732 to 731 at that line only. The solver was built at 73d38a1c and not used.
