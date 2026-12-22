# T785 plan (issue #388)

Filed after the runs were finished, so no step of it was fixed before a number was seen. The rule below is the one on #388 as filed. It was not changed. The coordinator approved the extra baselines in item 3 before they were read.

## Rule as filed

Correction check, no new hypothesis. For each of T086, T127, T157, T201, T294, T363, T365, T373, T386 (producers of F084, F124, F159, F203, F296, F371, F373, F380, F415 per `results/t763/finding_audit.csv`):

1. Run the original script unedited through its own reader and compare with the logged file. Report any that do not reproduce.
2. Run it again through a reader that keeps whole `@ddd;` rare-glyph words as T621 reads them, by T762's method, all else equal.
3. Report logged, reproduced and as-written values, and whether the verdict by the finding's own rule changes. List corrections as file, id, column, old, new. `findings.csv` stays untouched.

## Method

`scripts/t785_rerun.py` runs a producer script unedited in a child interpreter:

- `unpatched`: the repository readers as they are.
- `rare`: every complete `@ddd;` in a locus line of ZL3b-n and IT2a-n is read as one private-use character. The one `re.fullmatch(r"[a-z]+", ...)` word filter in each of the seven reader modules (`vx`, `t328_gap_junction`, `t130_133`, `t127_129_092`, `t294_catchwords`, `t086_087_line_shape`, `t201_205`) is widened to accept it, and `song_check.TOK` gets the same character. Output is mapped back to `@ddd;`.
- `-discard` variants rewrite `vx.lines` to the brace handling in force when F124 and F123 were logged (`{...}` dropped with its letters).

`scripts/t785_run.sh` runs all jobs four at a time at `nice -n 10`. `scripts/t785_heads.py` counts how many page-first and paragraph-edge words the swap moves, as a check on the reader.

## Baselines and gaps

- The current `vx.lines` keeps the letters inside braces. F124 (T127) reproduces only under the logged-era reader. T127 and T123_126 are reported both ways, each against its own baseline.
- `dl/cantus/csv/chant.csv` is absent. T123_126 runs with an empty `chant.csv`, and T123's table (lines 5-7) is excluded. T126's tables, which carry F123, do not use it.
- `dl/bible/Vietnamese.xml` is absent, so T127 stops in its T129 section after the T127 and T128 tables are printed. That is enough for F124 and F125.
- IT2a has no shifted units (T763) and is expected to be identical. T386's six scripts were run on both transcriptions to confirm it.
- Post hoc, labeled: `scripts/t785_planet_posthoc.py` lifts T386 test 4's Latin Bible control gate so the Voynich rows print when the gate fails. It is not the rule as filed.
