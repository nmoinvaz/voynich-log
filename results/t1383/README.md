# T1383: recount of T178 (F180) and T181 (F183)

**Verdict: supported.** Under the reviewed code's convention every deciding value matches and both
calls follow. The counts and exact values match to the last printed digit. The seeds in
`t177_183.py` (7 for the Latin wrap, 3 for the A and B samples) also give the logged random values.
The committed loader reproduces them, so no older loader is needed.

| Value | Logged | Recount | Kind |
|---|---:|---:|---|
| T178 A, final / other | 0.66 | 0.6567 | exact |
| T178 B, final / other | 0.63 | 0.6319 | exact |
| T178 Latin wrapped | 0.73 | 0.6948 (seed 7: 0.7272) | mean of 1000 draws, sd 0.0284 |
| T178 Dante | 1.00 | 0.9967 | exact |
| T181 JS A vs B | 0.0942 | 0.0944 (seed 3: 0.0942) | mean of 1000 draws, sd 0.0009 |
| T181 JS A halves | 0.0054 | 0.0053 (seed 3: 0.0054) | mean of 1000 draws, sd 0.0004 |
| T181 JS B halves | 0.0049 | 0.0045 (seed 3: 0.0049) | mean of 1000 draws, sd 0.0003 |
| T181 JS Latin vs Italian | 0.1788 | 0.1788 | exact |
| T181 JS Latin halves | 0.0161 | 0.0161 | exact |

Paragraph counts (300, 4753, 232, 417) match. `checks.csv` has every row. No row fails.

## Blind pass

Counts made before the reviewed code was read are in `blind.tsv` (commit e37f03ed). They did not
reproduce the report, because the report and task rows leave these steps out. Only the A and Latin
paragraph counts matched.

| Value | Logged | Blind |
|---|---:|---:|
| A ratio | 0.66 | 0.653 |
| B ratio | 0.63 | 0.638 |
| Latin wrapped | 0.73 | 0.637 |
| Dante | 1.00 | 1.010 |
| JS A vs B | 0.0942 | 0.1192 |
| JS A halves | 0.0054 | 0.0550 |
| JS B halves | 0.0049 | 0.0160 |
| JS Latin vs Italian | 0.1788 | 0.1583 |
| JS Latin halves | 0.0161 | 0.0196 |

Both calls also followed in the blind pass.

## Unstated steps

`unstated.csv` gives the effect of each, switching one step at a time.

| Step | Reviewed code |
|---|---|
| Glyph unit | `cth ckh cph cfh ch sh` count as one |
| Words with `?` or `@` codes | dropped whole |
| `<~>` | removed, which joins the two words |
| Paragraph bounds | `<%>`, an `@` locus or a new page. `<$>` is not used |
| Latin width pool | non-final lines of all A and B paragraphs |
| Latin width draw | one per chapter |
| Latin width scale | times 5.4/4.4 |
| Dante grouping | consecutive 3-line blocks |
| A and B samples | random samples of n words; the halves are halves of the sample |
| Pair boundaries | `^` and `$` count as symbols |
| Latin and Italian words | runs of letters and marks |

## What the reader should know

- **The T181 halves are random halves.** Contiguous halves in file order give 0.048 for A and
  0.018 for B (`unstated.csv`, sample row), against 0.0054 and 0.0049. "Far more than halves" then
  holds by about 2x for A, not 17x. The T181 rule does not use the halves, so the call stands.
- **The Latin control depends on the seed.** It is 0.75 or less in 963 of 1000 draws, range 0.62 to
  0.79.
- JS(A,B) is at least half of JS(Latin, Italian) in all 1000 draws.

## Slips

1. **Dante control, `scripts/t106_verse.py:23-24`.** The slice starts at "Nel", so the poem's first
   line has lost its two-space indent and the filter drops it. `scripts/t177_183.py:60` then cuts
   consecutive 3-line blocks across stanzas and cantos. Only 1,547 of the 4,753 "tercets" are printed
   tercets. Real stanzas give 1.010 in place of 0.997 (4,714 paragraphs). The control still passes.
2. **Latin widths, `scripts/t177_183.py:54`.** "Wrapped to Voynich widths" is one width per chapter,
   scaled by 5.4/4.4. Neither the task row nor the report says so.
3. **Issue #986**, not a T178 file: it says T181 compares word distributions. The report
   (`results/t177_183.md:46`), the task row and F183 say glyph pairs, which is what was run and what
   decides here. Word JS would be 0.483 for A vs B and 0.887 for Latin vs Italian (`summary.tsv`).
4. `t177_183.py` reads `voynich_20261028/data/ZL3b-n.txt`, which is no longer in the repository.
   `dl/ivtff/ZL3b-n.txt` (sha256 `bf5b6d4a...`) reproduces the values.

## Exposure

`t177_183.py`, its imports and its logs were not read until the plan and blind counts were pushed. In
earlier tasks I had read `t201_205.py`, `t156_161.py`, `t162_169.py`, `t184_192.py`, `vx.py` and the
T142 and T146 scripts. `t156_161.py` and `vx.py` turn out to be imports of T178 and T181, so the
blind parse is not free of that exposure.

## Commands

Run from the repository root with Python 3.14.10. Both scripts were run twice and the outputs
compared with `cmp`.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1383_blind.py <dl> results/t1383/blind.tsv` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1383_recount.py <dl> results/t1383` | 0 |
| `cmp` of `blind.tsv`, `checks.csv`, `unstated.csv`, `summary.tsv` | 0 |

`<dl>` is `~/Source/voynich-log/dl`.
