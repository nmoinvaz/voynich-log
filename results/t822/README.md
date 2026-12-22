# T822 · Do five findings whose inputs move under ZL's other readings hold under them?

[Issue 425](https://github.com/nmoinvaz/voynich-log/issues/425) · [T813 builder](../../scripts/t813_variants.py) ·
[T807 flags](../t807/README.md) · [Verdicts](verdicts.csv) · [1,000-draw companions](companion.csv) · [Manifest](manifest.csv)

**Yes, all five hold.** With every one of ZL's 817 bracketed groups read at its
second branch (T813's V1), each producer gives the verdict its own rule gave on
the original file. Every number moves a little. No call changes and no gate fails.

| Finding | Producer | V0 (original, reproduced) | V1 (all second branches) | Gate on V1 | Call |
|---|---|---|---|---|---|
| F296 | T294 | quire ends 0/17 exact, 0/17 one-edit; next page 5/225 and 25/225; random 45/4457 and 286/4457 | quire ends 0/17 and 0/17; next page 5/225 and 25/225; random 46/4457 and 289/4457 | none | **holds** |
| F296 | T294 | next page over random: 2.20 exact, 1.73 one-edit | 2.15 exact, 1.71 one-edit | | (coordinator's extra ratio) |
| F373 | T365 | AH end undecided, other nine edges refuted | same ten verdicts; one top-three share moves (B B end 12% to 11%) | none | **holds** |
| F763 | T679 | ZL later edges 624, raw share .0417, upper p .365 (excess .0358, .260); spread | 620 edges, raw .0419, upper p .355 (excess .0364, .217); spread | controls clean 0/20, plant 20/20 in all three readings | **holds** |
| F874 | T782 | ZL excess +.0282, p .0434 against .0125; IT2a +.0328, p .0246 against .05; undecided | ZL +.0288, p .0413; IT2a unchanged; undecided | ZL plant 20/20, false 0/20 (V0 1/20); IT2a false 4/20, untestable as before | **holds** |
| F880 | T789 | ZL excess +.0282, +.0228, +.0145 over sets a, b, c (p .043, .088, .200) | +.0288, +.0243, +.0162 (p .041, .076, .173) | ZL gates pass on a, b, c; IT2a fails on a and b, passes on c, as before | **holds** |

IT2a has no brackets. Its outputs are byte-identical to V0 in T679, T782 and T789.
GC2a also does not change.

## Rules applied

The coordinator approved these fills before any V1 run. None of the five producers prints a call for
the whole finding, so the call is made from each producer's own printed quantities.

| Finding | Holds if | Untestable if |
|---|---|---|
| F296 | quire-end exact and one-edit matches stay 0, and next-page exact and one-edit rates stay above the random-page rates | not applicable, no gate |
| F373 | the ten per-edge verdicts printed by T365 equal V0's | not applicable, no gate |
| F763 | the Verdict column of T679 equals V0's for ZL3b, IT2a and GC2a | controls fail (clean over 1/20 or plant under 18/20) |
| F874 | T782's overall call, ZL gate and IT2a gate equal V0's | the ZL gate fails |
| F880 | in both readings the excess falls from set a to b to c, and no ZL set b or c score reaches its bar with a passing gate | a set's gate fails (reported per set) |

## What moved

The T807 flags said 47 of 225 page transitions and 6 of 17 quire joins in T294, 4 of 66 section-H last words in
T365 and 37 of 624 later-line words in T679 read differently under the second branches.

* **T294.** Only the random-page chance row moves (45 to 46 exact, 286 to 289 one-edit) and the foot or first words of five quire
  joins. None of the 17 quire ends gains a match.
* **T365.** One cell changes, the share of the top three last words of B B (12% to 11%).
* **T679.** The 620 later edges (624 on V0) change the seven edge counts by at most 3. With V1 the o→q pool
  has 126 edges, so the 20% single-pair control is feasible for ZL (124 needed). It calls 0/20 and
  0/1000 formula. On V0 it was infeasible.
* **T782.** ZL's score, null mean and p move slightly. The 400-set false-alarm count drops from 5 to 2.
* **T789.** The same pattern in all three sets. The order a over b over c holds.

## The one input edit

T679 checks its own edge counts against the ZL3b column of T658's table of the seven pairs. T658 itself
cannot be rerun unedited on V1: its frozen eligibility list stops it with "eligibility list changed".
The tree's copy of `results/t658/tables.md` therefore has only the seven ZL3b counts replaced, with
the counts from T658's own loader on V1. The seven pairs stay as T658 chose them on V0.

| Pair | V0 | V1 |
|---|---:|---:|
| q→ch | 63 | 62 |
| q→sh | 52 | 51 |
| o→q | 130 | 132 |
| d→q | 119 | 118 |
| y→o | 94 | 94 |
| y→d | 114 | 111 |
| s→q | 75 | 75 |

The same table is [t658_zl3b_counts.csv](t658_zl3b_counts.csv). T789's check against T782's archived numbers
reads the V1 T782 outputs on V1 (T782 runs first).

## Bars from 1,000 draws

Reported beside each 20-draw bar. They change no call. The 1,000-draw runs use text-substituted copies of
the producers in the tree (T679 `range(1, 21)` to `range(1, 1001)`, T782 `TRIALS = 20` to `1000`, T789 importing
that copy with its archive check off), the same seeds, and the 20-draw limits scaled by proportion.
T294 has no bar under 200 draws (its chance row is 4,457 draws). T365 has no draws.

| Item | V0 20 draws | V0 1,000 | V1 20 draws | V1 1,000 |
|---|---|---|---|---|
| F763 ZL3b controls clean / plant | 0/20, 20/20 | 0/1000, 1000/1000 | 0/20, 20/20 | 0/1000, 1000/1000 |
| F763 IT2a controls | 0/20, 20/20 | 0/1000, 1000/1000 | same | same |
| F763 GC2a controls | 0/20, 20/20 | 0/1000, 1000/1000 | same | same |
| F874 ZL gate plant at 3% / false sets | 20/20, 1/20 | 1000, 10 | 20/20, 0/20 | 1000, 9 |
| F874 IT2a gate | 20/20, 4/20 (fails) | 1000, 55 (passes) | same | same |
| F880 set a ZL | 20/20, 1/20 | 1000, 10 | 20/20, 0/20 | 1000, 9 |
| F880 set b ZL | 20/20, 1/20 | 1000, 10 | 20/20, 0/20 | 1000, 12 |
| F880 set c ZL | 18/20, 0/20 | 867, 12 | 20/20, 0/20 | 947, 15 |
| F880 set a IT2a / b IT2a / c IT2a, false sets | 4/20, 3/20, 2/20 | 55, 65, 62 | same | same |

Every 1,000-draw bar passes in both variants. The IT2a false-alarm rate is 5.5 to 6.5% at 1,000
draws, near its alpha of .05. The 4/20 and 3/20 that fail the 20-draw limit are consistent with sampling
noise at 20 draws, so the IT2a untestable call in F874 and F880 rests on a 20-draw limit. Per the rule the
call stays untestable. That is a point for a follow-up, not a change.

## What ran

Through `scripts/t822_wrap.py` and `scripts/t822_run.sh`, in a tree that holds a byte copy of `scripts/`, symlinks to
the other `results/` folders, real output folders, and overlay copies of the research repo and the dl folder in which
only `ZL3b-n.txt` is a real file (V0 source bytes or V1 from T813's builder: 817 edits, sha256
`3258d917…`). The producers run unedited under `nice -n 10`, one thread, `PYTHONHASHSEED=0`, at most three at a
time. An audit hook records every file read. A V1 step fails if it opens any file with V0's ZL3b bytes.

| Step | V0 | V1 |
|---|---|---|
| T294 catchwords | exit 0 | exit 0 |
| T365 paragraph formulas | exit 0 | exit 0 |
| T679 pairs | exit 0 | exit 0 |
| T782 fixture, gate x2, score x2, fa x2, report | exit 0 | exit 0 |
| T789 pairs | exit 0 | exit 0 |
| 1,000-draw companions (T679, T782 gates x2, T789) | exit 0 | exit 0 |

* **V0 against the archive.** 25 outputs (T294, T365, T679 tables, all T782 and T789 files, the seven T782 logs and
  the report log) are byte-identical to the archived files.
* **Rerun.** V1 was run a second time from a fresh tree: all 26 logs and result files are byte-identical.
* **Probes.** Before the fills, T679 on V1 stopped at "T658 edge count mismatch" and T658 on V1 at "eligibility
  list changed". Those two runs produced no scores.

`python3.14 scripts/t822_collect.py WORK RERUN_WORK` copies the outputs here and rebuilds `verdicts.csv`,
`companion.csv` and `manifest.csv` (input digests, script digests, output digests). No graph is drawn: the
tables carry five comparisons that fit in a line each.

## Limits

* The five findings are tested under one joint choice, V1. Other mixtures of branches are not tested here.
* F763's seven pairs were chosen on V0. Whether T658 selects the same pairs on V1 is a separate question.
* F296 and F373 have no gate or control, so "holds" there means only that the printed quantities keep their direction and class.
