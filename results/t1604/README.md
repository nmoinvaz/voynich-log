# T1604: blind recount of T145 (F155)

## Verdict

**Refuted, narrowly, under the frozen plan: one count differs under the stated rule.** The row says
chant staff lines are Volpiano `7`. The T145 code does not split at a `7` that sits beside a
missing-music mark `6`. Splitting at every `7` gives 2,889 chants, not 2,853.

With the code's own reading of `7`, all 15 deciding values match. Under both readings both gates
hold and the call stands: chant staff lines do not avoid the previous line's first note (1.02x),
Voynich lines do (0.39x A, 0.58x B).

If the `6` handling is ruled an unstated step instead of a departure from the row, the verdict is
supported.

## Deciding values

`own` uses the reviewed conventions with fresh shuffles (`random.Random(1604)`, 200 draws).

| Value | T145 | own, code's `7` | own, every `7` | exact, code's `7` |
|---|---:|---:|---:|---:|
| Chants | 2,853 | 2,853 | **2,889** | |
| Chant real share | 20.7% | 20.74% | 20.71% | |
| Chant shuffled share | 20.3% | 20.33% | 20.31% | 20.33% |
| Chant ratio | 1.02 | 1.020 | 1.019 | 1.020 |
| Chant p | 0.960 | 0.950 | 0.940 | 0.93 |
| A pages | 114 | 114 | 114 | |
| A real share | 4.7% | 4.71% | 4.71% | |
| A shuffled share | 12.2% | 12.20% | 12.20% | 12.17% |
| A ratio | 0.39 | 0.386 | 0.386 | 0.387 |
| A p | 0.005 | 0.005 | 0.005 | 2.9e-25 |
| B pages | 82 | 82 | 82 | |
| B real share | 8.3% | 8.35% | 8.35% | |
| B shuffled share | 14.5% | 14.34% | 14.34% | 14.42% |
| B ratio | 0.58 | 0.582 | 0.582 | 0.579 |
| B p | 0.005 | 0.005 | 0.005 | 9.5e-23 |

Replaying the code's seeds (`random.Random(7).sample`) with my own loaders gives the report's
tuple exactly: ratio 1.0218554023342048, p 0.9601990049751243, 2,853.

The negative control shifts each of the 15 targets; all 15 shifted targets fail.

## The `7` beside `6`

`scripts/mx.py` ranks a gap (`6`) above a staff break (`7`) and keeps one mark per word.
T145 splits only at staff and page breaks, so the gap hides the break.
Example, `dl/cantus/csv/chant.csv:68424`: `...---3---6------67---lk-...`. The next staff line starts
on a known note, `l`, and the code joins it to the line before.

- In the 20,000-row sample, 127 such breaks have the `6` only before the `7`, so the new line's
  first note is known. In 54 the `6` follows the `7`, so the line's start is missing.
- 48 chants with 4 or more lines under either reading are read differently. 36 of them enter the
  set only when split. All are in merged_breaks.csv.
- Splitting only where the line's start is known, or dropping lines whose start is missing,
  gives 2,871 chants. No reading that splits a known start gives 2,853.

## Unstated steps

Each was taken from the reviewed code. "Alternative" changes that one step. Full rows are in
unstated.csv.

| Step | Code's convention | Alternative and result |
|---|---|---|
| Chant sample | 20,000 rows with Volpiano, `random.Random(3).sample` | all rows: 9,293 chants, 1.012x. Seeds 0, 1, 2, 4: 2,887-2,929 chants, 1.005-1.040x |
| Row order before sampling | source, folio, sequence (`mx.load`) | CSV order: 2,946 chants, 0.997x |
| Minimum lines | 4 per chant or page | 2: 11,773 chants, 1.011x. Voynich unchanged |
| Volpiano notes | `i w x y z 0 1 2 8` dropped, capitals lowercased | keeping `8`: unchanged |
| Loci | P only | all loci: A 0.607x, B 0.696x, B just inside the 0.7 gate |
| Pages | `f<n>r/v`, so no fRos | with fRos: B 83 pages, 0.578x |
| First glyph | `ch sh cth ckh cph cfh` are one glyph | single letters: A 0.430x, B 0.590x |
| Words | only all a-z words; the line starts at the first | first letter of any word: A 4.85%, B 8.05% (both miss) |
| Braces | letters in `{}` kept | deleted: A 4.85%, B 8.09% (both miss) |
| Pooling | adjacent pairs within a unit, pooled over units | not varied |
| p | (1 + draws <= real) / (draws + 1) | not varied |

`[a:b]` reads `a`, and `<->`, `.` and `,` split words (`vx.lines`); not varied.

## Loader of the logging date

The committed loader (braces kept) reproduces T145, so it is the one judged. With braces deleted,
A and B have 70 and 193 same-start pairs, which are T143's observed counts, and 4.9% and 8.1%,
which are T127's shares. So T127's and T143's values come from the brace-deleting loader, from before T155's fix,
and T145's from the brace-keeping one.

## How independent

- plan.md was pushed before any count, and the blind counts (blind.json, commit 521955da) before
  I opened the T145 script, mx.py or vx.py in this session. results/t1550/ and T1550's closing
  comment were never opened.
- **Not fully blind to the loaders.** My memory note from T1597 records that `mx.parse` ends a word
  at a mid-word staff break, and that importing `mx` and `vx` needs `sys.argv`. An earlier session
  of mine therefore read at least part of `mx.py`, which the T145 script imports.
- The blind pass did not reach the values. It had 38,050 chants and ratios of 1.005, 0.432 (A) and
  0.572 (B), because the sample of 20,000, the 4-line minimum and the ch/sh glyphs are unstated.
  It agrees on direction only. The other selections fixed in plan.md gave 10,680 to 38,050
  chants.
- The staff-line parse is new code. From T1597 it keeps only the knowledge that `7` is the
  staff break in Volpiano.
- After the push, t1604_cross.py runs the reviewed `mx` and `vx` loaders beside mine: the same
  first notes in all 20,000 sampled rows, the same Voynich pages, and results/mx_chants.json
  equals a fresh read of chant.csv.

## Notes

- blind.json's `exact_p` of 0 for A and B is a trimming artifact; judged.json has the values.
- No value depends on set or dict order. The two runs used hash seeds 0 and 4.
- Not rebuilt: the solver (stdlib task). Solver commit 73d38a1c.

## Rerun

    sh scripts/t1604_run.sh ../../voynich-log/dl ../../voynich-research <second-out>

About 18 minutes on surface-laptop-4: two full runs, Python 3.10.0, one process.
