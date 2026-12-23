# T1115 plan

Replay of T829. Written and pushed before any replay output. The rule is issue #718's.

## Commands

`scripts/t1115_run.sh` runs, in order, T829's scripts unchanged with their own seeds (Random(829) labels):

| Step | Script and mode |
|---|---|
| fixture | t829_junction.py fixture |
| placebo | t829_junction.py placebo |
| gate (subset) | t829_junction.py gate |
| score | t829_junction.py score |
| after (subset) | t829_after.py |
| graph | t1115_t829_graph.py |

Outputs go to results/t1115/replay/. Python 3.14 and numpy, as scripts/t829_run.sh. nice -n 10, one
BLAS thread. scripts/t1115_wrap.py sets the pool to one worker. scripts/t1115_t829_graph.py is
t829_graph.py with only the output folder line changed. No solver is used.

Inputs: ZL3b-n.txt and IT2a-n.txt in ~/Source/voynich-log/dl/ivtff, sha256 equal to T829's plan.

## Run time

One match and one nothing gate run per file took 3 tests, about 4 CPU seconds and 21 s of wall time
at a load average near 150. The full gate is about 3,200 such tests: about an hour of CPU and several
hours of wall time here. With the other steps the full replay exceeds 1 hour.

## Subset, chosen before any output

| Part | Scope |
|---|---|
| fixture, placebo, score | full: every real-text number, both files, A and B |
| gate | ZL only, arms match and junction, all 200 runs each |
| after | ZL only, all 200 runs |
| graph | full |

Not replayed: the IT2a gate and after, and the ZL arms nothing, drift, line and shorten. Runs are seeded
by file, arm and run number, so cutting arms does not change the ones kept. The wrapper cuts the file
list and arm list for the gate and after steps only. The score reads the subset gate.json, whose "pass"
then covers the two replayed arms.

Time cap: 5 hours.
