# T1587: recount of T631 (#1190)

**Verdict: supported.** T631's numbers follow from its rule. All 69 deciding rows pass, both gates
come out as logged and the call is control-failed. No manuscript line start was scored and nothing
was decoded.

| Value | ZL3b-n | IT2a-n |
|---|---:|---:|
| matched line ends | 2581 | 2588 |
| m excess / z | +.142 / 36.2 | +.152 / 33.9 |
| ch openings changed / eligible | 103 / 299 | 111 / 324 |
| hit share / reference | .356459 / .540547 | .363844 / .490897 |
| adjusted p | 1 | 1 |
| already-y openings matching no glyph | 105 / 315 | 108 / 326 |

The plant fails the pairing test in both transcriptions, and does so for all 2,000 other seed pairs.

## Blind pass and judged pass

The blind counts (blind/counts.json, commit 1b78c4ad) were pushed before any T631, T375 or imported
script was read. They gave the same call with other counts: ch changed 99/287 (ZL) and 103/300
(IT), shares .343 and .367, references .522 and .539, m z 31.0 and 32.2. Under plan.md's tolerances
4 of 69 rows fail for the blind reading (checks_blind.csv): matched line ends and m excess in each
transcription. The conventions in unstated.csv account for the gap. With the code's conventions, in
this recount's own code, every value matches to its last printed digit. checks.csv judges that run.

The reader at logging time kept braced letters, as the committed one does (t328_gap_junction.py has
a single commit). There is no separate logged-era value to report.

The plan's tolerances for values set by one plant draw are wide (74 openings around 299). They did
not matter, since the judged values match exactly.

## Exploratory

- T631's plan asks for the excess z rule on the plant too. Its code stops at the failed pairing and
  never computes it. Here the planted data give y z 8.74 and 7.51, ch z -8.37 and -6.46, so both z
  bars pass. The plant is lost on the pairing test alone.
- toggles.csv puts one convention at a time back to the blind reading.

## What ran

From the log worktree. `<scratch>` is any empty folder.

| Command | Exit |
|---|---:|
| `sh scripts/t1587_blind.sh ~/Source/voynich-log/dl/ivtff results/t1587/blind <scratch>` | 0 |
| `python3 -I -B scripts/t1587_toggle.py ~/Source/voynich-log/dl/ivtff results/t1587/toggles.csv` | 0 |
| `sh scripts/t1587_run.sh ~/Source/voynich-log/dl/ivtff <scratch>` | 0 |
| `python3 -I -B scripts/t1587_checks.py results/t1587/blind/counts.json results/t1587/blind/counts.json results/t1587/checks_blind.csv` | 0 |

Each was run under `nice -n 10`. The blind and judged runs were each made twice and compared byte
for byte, as was checks.csv. Hash seeds 0 to 4 (`env PYTHONHASHSEED=K python3.14 -B -s`, registered
draws only) gave identical files, so no value depends on set order. T631's own scripts were not run.

The plan was corrected once before any count: its first excess definition did not follow T375's
table text (commit a0ee21e0).

## Slips

- findings.csv:708 gives the ZL hit share as .357; it is .356459, so .356. The same row already
  notes this (T1163).
- results/t631/plan.md:6-7: "F391 corrected F383 and F388 cautions that simply finding another
  spelling mid-line need not identify a partner" does not parse.
- results/t631/plan.md:35 applies the excess rule to the plant; scripts/t631_forms.py skips
  it when the pairing fails (above).
- tasks.csv:1588 (T1587's hypothesis) says "about a third of y openings have no mid-line match". T631
  says this of the already-y openings. Of all planted y openings it is about a quarter (108/418 ZL,
  110/437 IT).
