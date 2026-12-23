# T1576 · Recount of T822 (F913)

[Issue 1179](https://github.com/nmoinvaz/voynich-log/issues/1179) · [Plan](plan.md) · [Checks](checks.csv) ·
[Unstated steps](unstated.csv) · [Byte comparisons](identity.csv) · [Exit codes](exits.csv) ·
[Files read](reads.csv)

**Supported.** With all 817 ZL bracketed groups at their second branch, the five findings keep
their calls. All 164 deciding rows match exactly. Of 296 rows, 295 match; the one that does not
is a sentence in T822's report, which decides nothing.

| Finding | V0 (original) | V1 (second branches) | Gate on V1 | Call |
|---|---|---|---|---|
| F296 | quire ends 0 of 17; next page over random 2.20 exact, 1.73 one-edit | 0 of 17; 2.15, 1.71 | none | holds |
| F373 | AH end undecided, nine edges refuted | same ten verdicts | none | holds |
| F763 | ZL raw share .0417, p .365, spread | .0419, p .355, spread | controls pass | holds |
| F874 | ZL +.0282, p .0434; IT2a +.0328, p .0246; undecided | ZL +.0288, p .0413; IT2a same; undecided | ZL passes, IT2a fails | holds |
| F880 | ZL +.0282, +.0228, +.0145 (p .043, .088, .200) | +.0288, +.0243, +.0162 (p .041, .076, .173) | ZL passes a, b, c | holds |

The V1 input was built by `scripts/t1576_v1.py`: 817 groups, sha256 `3258d917…`, T813's digest.

## What ran

Scratch trees sit outside the repository, written `<scratch>` here. All commands run from the
worktree root. `W` stands for `python3.14 -I -B scripts/t1576_wrap.py`.

| Command | Exit |
|---|---:|
| `W <scratch>/run0 0 V0 build,t294,t365,t782,t789,t679`, then the same for V1 | 0, 0 |
| `W <scratch>/run1 1 V0 …`, then V1, the same steps with hash seed 1 | 0, 0 |
| `W <scratch>/seed2 2 V0 build,t294,t365`, then V1; also seeds 3 and 4 | 0 (six runs) |
| `W <scratch>/comp 0 V0 build,x679,x782,x789`, and V1 beside it | 0, 0 |
| `W <scratch>/probe 0 V1 build,probe679` | 1, the expected stop |
| `python3.14 -I -B scripts/t1576_collect.py <scratch>/run0 <scratch>/run1 <scratch>/comp <scratch>/seed2 <scratch>/seed3 <scratch>/seed4` | 0 |

* **V0 against the archive.** All 25 files are byte-identical.
* **Against `results/t822/`.** 25 of 25 files and 8 of 8 companion JSON files, for V0 and again
  for V1. The T679 and T789 companion tables also match byte for byte.
* **Two runs.** Hash seeds 0 and 1 give identical files. T294 and T365 are also identical over
  seeds 2 to 4. A second collector run gave the same `checks.csv`.
* **Isolation.** No V1 step opened V0's ZL3b bytes, and no producer started a process.
* **The one input edit.** T679 run on V1 with T658's column as archived stops at
  "T658 edge count mismatch for ZL3b qC". The seven V1 counts match T822's.

## Unstated steps

None changes a number or a call.

| # | Step | T822's code | Effect |
|---|---|---|---|
| 1 | Lines V1 edits | locus lines only | none, same digest |
| 2 | F880 when a gate fails | never untestable; IT2a sets a and b enter the order test with failed gates | none; without them ZL still falls a > b > c with passing gates |
| 3 | F880 on V0 | must hold as well as on V1 | none |
| 4 | F763 rows and controls | all six Verdict cells; any reading's controls can make it untestable | none |
| 5 | Producer environment | the caller's, plus seed 0 and one thread | none |
| 6 | Old result folders | t679, t782 and t789 start empty | none |
| 7 | T789 and the T782 report phase | run side by side | none |

## Text slips

1. `results/t822/README.md:40` says the foot or first words of **five** quire joins move. They
   move in **six**. Five is the number of lines that differ in `t294.md`, which prints only the
   first eight foot words. In f72v1 → f73r the foot gains `odchdy` and `okchody` past that cut.
   Line 37 of the same report gives T807's 6 of 17. No match count changes.
2. `findings.csv:914` calls 5.5 to 6.5% "IT2a's T782 false-alarm rate at 1,000 draws". T782's own
   gate gives 55 of 1,000, 5.5%. The 6.5% is T789's set b.

One weakness in T822's code: `scripts/t822_collect.py:170` counts a file that is missing from the
rerun as identical. The "26 of 26" in F913 still stands, since all 26 files are present and equal
in this recount.

## Independence and deviations

* No `t822_*` or `t813_*` script was opened before the scripts and tables were pushed
  (`5334c7f4`). I remember no T822 code from an earlier task.
* Read before the counts: `results/t822/`, the T822 row, F913, the five findings' rows, the five
  producers with `t782_run.sh`, `results/t294.md`, `results/t365.md`, and the V1 digest line of
  `results/t813/V1/inputs.csv`.
* The producers import modules read in earlier tasks: `anomaly_map`, `mx`, `vx`, `scorecard`,
  `song_check`, `t130_133`, `t280_s79_pages`, `t325_oddity_screen`, `t347_design_sweep`,
  `t362_square`, `t442_ivtff`, `t442_load`, `t637_openings`.
* 17 rows of `checks.csv` were added after reading T822's code: the five calls, more report
  claims and the seed 2 to 4 comparisons. The earlier rows are unchanged, and so are the producer
  outputs under `V0/`, `V1/` and `companion/` since `5334c7f4`.
* The issue names surface-laptop-4 and Python 3.10. This ran on the Mac mini with Python 3.14.
  The producers run under `uv run --with numpy`, which T679 needs.
* Two first attempts stopped on faults in my own wrapper, before any count was compared. Their
  trees were discarded.
* Not run: T658 on V1, which T822 reports as stopping at "eligibility list changed". It is not one
  of the five producers. T807's flag counts were not recounted beyond the quire joins.
