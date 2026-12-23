# T1479: recount of T412d and T412d2

## Verdict: refuted, on four deciding rows of 708

The map itself reproduces. Every count, share, R, interval, bits and z for the Voynich and the
natural pairs matches in T412d's tables; the free-plant row is the exception. The control passes. All 306 non-deciding rows (T412d2) match.

The frozen rule needs every deciding value to match, and four do not:

| Row | Logged | Recount | Tolerance | Cause |
|---|---:|---:|---:|---|
| F446 a/o frame share, IT2a B | .45 | .4423 | .0062 | summary figure; T412d's table prints .442 |
| free plant R | .001 | -.0023 | .0018 | one random plant |
| free plant R, upper end | .010 | .0063 | .0033 | one random plant |
| free plant page bits | +.0043 | -.0011 | .0043 | one random plant |

- The concrete case is F446's "a/o .45". The four cells are .446, .455, .446 and .442. Their
  mean, .447, rounds to .45. The check written before the recount's own values were seen
  judges each cell, so the row stays failed.
- The three plant rows fail because the tolerance in plan.md counts only the null shuffles and
  not the choice of plant. That tolerance is left as set. Over 20 plants (exploratory) the SD
  is .0026 for R, .0028 for the upper end and .0058 for page bits, and all three logged values
  sit inside the range. The plant reads "free stroke" every time.

## One map entry holds only within tolerance

IT2a A q before o reads context-set in T412d on z 4.1 against a cut of 4. The recount gets
3.95 (40 draws), which would make the A verdict "undecided". It passes because the gap is
inside the tolerance.

Exploratory, 10,000 draws: IT2a A q has z 3.86 and ZL A a/o has z 4.00 (next glyph), both on
the cut. So "set by neighbors" for q and a/o in Language A is not stable to the draw count.
The other context-set A cells stay above 4.

## What ran

Python 3.14, standard library, one process at nice 10. All exit 0.

    python3.14 -B -s scripts/t1479_recount.py <dl> results/t1479/blind.json      # at commit 1758ecf3
    python3.14 -B -s scripts/t1479_recount.py <dl> results/t1479/recount.json --reviewed
    python3.14 -B -s scripts/t1479_recount.py <dl> results/t1479/braces_deleted.json --reviewed --delete-braces
    python3.14 -B -s scripts/t1479_check.py . results/t1479/recount.json results/t1479/checks.csv 100 40 100
    python3.14 -B -s scripts/t1479_explore.py <dl> results/t1479/explore.json

- The reviewed run was done twice (PYTHONHASHSEED 0 and 1); JSON and log are byte-identical.
  No value depends on set order.
- After the blind pass was pushed, the reviewed scripts t412d and t412d2 were run as they are.
  Both reproduce their reports byte for byte (exploratory).
- Blind pass: 512 of 669 deciding rows and 198 of 283 others matched. It read the reports and
  the three module docstrings, no code. The causes are in unstated.csv.
- With braces deleted: 640 of 708 deciding rows match. The logged values come from the
  committed loader, so that loader is judged.
- plan.md's sentence on the control is garbled. The rule applied is the docstring's: each
  language needs a final pair read context-set or spelled with z of 4 or more, and the plant
  must read free stroke.

## Text and code slips

1. `~/Source/voynich-log/findings.csv:447` (F446): "a/o .45"; the range is .44 to .46, as
   `results/t412/SUMMARY.md:12` has it.
2. `findings.csv:447` (F446): the natural pairs are called "swapped most often". They are the
   pairs sharing the most frames.
3. `scripts/t412d_switch_map.py:75`: the length guard counts a bare `dy` as a word without d
   (109 to 124 tokens a cell). Small effect.
4. `scripts/t412b_run_lengths.py:69`: the docstring says "page-bootstrap interval"; the code
   uses random halves of the pages.
5. `results/t412d/t412d.md:3`: the context null's 40 draws are not stated.
