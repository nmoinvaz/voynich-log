# T1169 · Replay the T575 paragraph comparison (#772)

Freeze before pilot. Worktree from ba64a16a. T575 last changed at 7b76a9bf.
No solver (last revision 73d38a1c). This is a replay of the original code.
My T794 inventory identified F653's paragraph membership and break inputs.
The independent recount is outside this work.

| Input | SHA-256 |
|---|---|
| Latin.xml | 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 |
| ZL3b-n.txt (data checkout and IVTFF) | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |

## Commands from the worktree root

CPython 3.14.5. The pilot times one exploratory seed and prints only timing.
Project 69 such calls (three checks, sixty seeds, six final tests) plus five
minutes for setup. Commit the estimate before continuing. If above one hour,
stop and declare a subset before proceeding.

```sh
export VECLIB_MAXIMUM_THREADS=1 OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
R=$HOME/Source/voynich-research
D=$HOME/Source/voynich-log/dl
O=results/t1169/replay
nice -n 10 mkdir -p "$O"
nice -n 10 python3 -I -B -u scripts/t1169_serial.py "$R" "$D/bible" "$O" "$D" "$O" pilot > "$O/pilot.log"
nice -n 10 python3 -I -B -u scripts/t575_topic.py "$R" "$D/bible" "$O" "$D" "$O" check > "$O/check.log"
nice -n 10 python3 -I -B -u scripts/t1169_serial.py "$R" "$D/bible" "$O" "$D" "$O" run > "$O/run.log"
nice -n 10 python3 -I -B -u scripts/t575_topic.py "$R" "$D/bible" "$O" "$D" "$O" final > "$O/final.log"
```

Use the unmodified source. Only run mode requests three workers.
The wrapper replaces multiprocessing.Pool with an ordered serial map.
This respects the process limit and preserves the initialized global context
on macOS. The same functions, seeds and input order apply.

Stop if the parse or running seed zero fails. Require the published controls
before the manuscript comparison. The final program checks the two arm counts
and seed zero internally. Report whether any p equals .05 since the code counts
p < .05 and the plan calls clean p > .05.

## Comparison

Compare all six output files bytewise. List each JSON field, log line and
Markdown row against its archived value. Report the strict comparison of
every raw decision input including both chapter percentiles and B's effect.
The JSD routine iterates over an unordered set (t459_hands.py:27).
F653 already records a difference near the last decimal. Do not search for
a matching hash seed or alter summation order.

Require exact published values in t575.md and F653, all integer counts,
permutation p values, controls and the decision. Report separately whether
even the unrounded deciding inputs agree exactly. Report any conflict
between these readings with file and line references for review.
Supported for exact decisive agreement, refuted for a decisive mismatch,
undecided for an unavailable run. The exploratory arm and descriptive
section split get the same comparisons. No change to F653.

Known archive details before running: check.log includes an empty chapters
field absent from the source. The plan lists four C pages and the report
lists three. Keep both observations. F653's historical interpretation
beyond the topic comparison is outside this replay.

## Pilot and scope decision

The [pilot](replay/pilot.log) exited 0 and printed no results.

| Step | Seconds |
|---|---:|
| One b2 seed | 1.355256 |
| 69 calls projected | 93.513 |
| With setup allowance | 393.513 |

Run the full replay. The coordinator confirmed the precision rule above.
Raw JSON differences alone do not decide. If summation order demonstrably
changes a published rounding, identify it as hash-seed drift and show both
values. Record both source locations even when printed values agree.
