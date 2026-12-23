# T1286 · Vocabulary on conjugate herbal leaves

**Supported under [#889](https://github.com/nmoinvaz/voynich-log/issues/889).**
In the matched sample, leaves from the same sheet share more vocabulary
on average than leaves from different sheets at the same distance.
Every matched pair belongs to hand 1 and Currier A. The result cannot
establish whether the scribe wrote the sheets flat or in reading order.

## Control

The [plan](plan.md) was pushed at `c5e59a51` before counting.
The [control](control/gate.csv) was pushed at `f22fe3b0` and
[reported before scoring](https://github.com/nmoinvaz/voynich-log/issues/889#issuecomment-7983792324).
Each [trial](control/plants.csv) replaced 5% of one leaf's tokens
with samples from its partner. The rule required upper p < .01.

| Reading | Detections | Required |
|---|---:|---:|
| ZL3b | 20/20 | 16/20 |
| IT2a | 20/20 | 16/20 |

This checks detection on the augmented corpus. The original corpus
already meets the cutoff, so the control alone cannot measure sensitivity
to the added tokens or calibrate false positives.

## Observed result

D averages each matched pair's word-count cosine minus the mean cosine
of its own comparator pool. Each draw substitutes one uniformly sampled
comparator per pair. Both readings meet D > 0 and upper p < .01.

| Reading | D | Draws ≥ D | Draws ≤ D | Upper p | Lower p |
|---|---:|---:|---:|---:|---:|
| ZL3b | 0.0678697697 | 0 | 20,000 | 1/20,001 | 1 |
| IT2a | 0.0686256004 | 0 | 20,000 | 1/20,001 | 1 |

[Full scores](control/score.csv), rows 2–3. Both tails include ties
and add one to the numerator and denominator. The two transcriptions
cover the same physical leaves.

## Coverage

[Leaves](control/leaves.csv) gives panel IDs, ZL3b header line numbers,
surviving ranks, exclusions and paragraph token counts. A leaf is a
quire and F code. Its sheet is a quire and B code. Distance counts
surviving leaf steps before filtering. For example, f11 and f13 are
adjacent in quire B. [Pairs](control/pairs.csv) lists every nonempty
stratum by reading, quire, distance, hand and language, with folio IDs
for both groups. The counts below apply to each reading separately.

| Quire | Eligible conjugates | Other eligible pairs | Matched conjugates |
|---|---:|---:|---:|
| A | 3 | 18 | 3 |
| B | 3 | 18 | 2 |
| C | 4 | 24 | 3 |
| D | 4 | 12 | 2 |
| E | 4 | 8 | 1 |
| F | 4 | 4 | 0 |
| G | 4 | 12 | 2 |
| H | 0 | 0 | 0 |
| O | 1 | 0 | 0 |
| Q | 2 | 0 | 0 |
| Total | 29 | 96 | 13 |

Of 60 eligible leaves, only those forming the 13 matched conjugates
contribute target cosines. The matched pools contain 37 other pairs.
The remaining 16 conjugates lack a comparator at their exact distance,
quire, hand and language. A comparator may share a leaf with a target.

## Arithmetic check after scoring

The [audit](audit.csv) reconstructs folio counts from the same reader,
normalizes each vector before taking dot products and checks D against
the saved scores to absolute tolerance `1e-14`. For each pair it also
takes the largest available comparator cosine minus its pool mean.
The average of these maxima bounds every draw under the specified null.

| Reading | Positive contrasts | Maximum possible pseudo-D |
|---|---:|---:|
| ZL3b | 9/13 | 0.0499026001 |
| IT2a | 10/13 | 0.0454500237 |

Both observed scores exceed those maxima. The minimum attainable
reported upper p follows from the finite pools. The rule samples
comparators only and holds their means fixed. Its p-values apply to
that procedure. [Pair contrasts](contrasts.csv) show the largest
positive difference at f19–f22 and the largest negative one at
f27–f30 in both readings. This check did not change the decision rule.

## Reproduction

Run from the repository root with the [pinned inputs](plan.md).
Python 3.10.21, standard library, one process at a time. The gate
uses a new directory. Inspect both pass flags before running score.
The score command also checks the gate.

```sh
set -e
dl=~/Source/voynich-log/dl/ivtff
out=$(mktemp -d)
python3 -I -B scripts/t1286_count.py gate "$dl" "$out/control"
cat "$out/control/gate.csv"
python3 -I -B scripts/t1286_count.py score "$dl" "$out/control"
python3 -I -B scripts/t1286_audit.py "$dl" "$out/control" "$out"
diff -r results/t1286/control "$out/control"
cmp results/t1286/contrasts.csv "$out/contrasts.csv"
cmp results/t1286/audit.csv "$out/audit.csv"
```

The parser, matching, replacement, cosine, tie and decision fixtures
passed. Repeated runs produced byte-identical CSV files.
