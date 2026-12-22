# T694 · Ordinary manuscripts can echo the word above

**Mixed by the registered rule.** Two of the nineteen manuscripts passing
the copying-rate control meet both echo thresholds. **Untestable at ZL's
peak.** No manuscript passed a later power check matched to that smaller
peak. The observed positives show that the pattern can occur in ordinary
prose. Its frequency at the Voynich's size remains unknown.

| Text | Pairs | Central O/E | z | Peak | 95% page interval for peak |
|---|---:|---:|---:|---:|---:|
| Voynich ZL3b-n | 19,984 | 1.098 | 7.12 | .053 | .020 to .087 |
| Paris chapter register LL123 (P1) | 6,035 | 1.333 | 8.92 | .176 | .054 to .274 |
| Middle Dutch Benedict’s Rule (H2) | 8,477 | 1.143 | 4.08 | .117 | .024 to .220 |

![Observed peaks and the recoveries under each control](t694.svg)

## What repeats?

Exact words account for most of the excess central initial matches in P1
and about half in H2. The P1 signal extends one word to the right. The Paris
register can include dates and lists of attendees. Lists could contribute
to the pattern. These counts cannot establish what the scribe looked at.

| Text | Exact excess | One edit, any initial | One edit, same initial | First letter only | Total same-initial excess | +1 O/E |
|---|---:|---:|---:|---:|---:|---:|
| P1 | +155.3 | +0.5 | −1.8 | +24.6 | +178.2 | 1.300 |
| H2 | +50.1 | −0.1 | +4.8 | +41.5 | +96.4 | .974 |

[T371's classes](classes.md) use its own shuffled expectations. A single edit
may replace the initial. Only the same-initial subset adds to the exact and
first-letter-only counts to give the total. The +1 ratio comes from item 6.
The two random streams give slightly different central ratios. The class
breakdown was requested after the results and is descriptive. For comparison,
[the existing ZL class table](../t371/t371_ZL3b-n.md) gives a larger excess of
initial-only pairs than of exact repeats.

## Which manuscripts could detect the effect?

The [reference](reference.md) reproduces T389's .053 peak. Its central
match count exceeds T371's shuffled mean by 318.870. Dividing this excess
by the number of expected nonmatches gives .019061060, rounded to .0191
for the registered plant. The earlier .0177 in F381 was inconsistent with
T371. The coordinator confirmed the correction before registration.

| Control | Passing texts | Positives among passing texts | Interpretation |
|---|---:|---:|---|
| Fixed copy rate .0191 | 19 of 21 | 2 of 19 | Mixed |
| Fitted mean peak .053 | 0 of 21 | No denominator | Untestable |

- **Registered.** The [plan](plan.md) preceded scoring. The
  [gate](gate.md) was frozen at `436cef2` before any ordinary manuscript
  score. D2 and D4 are descriptive. All other manuscripts passed. No
  unplanted trial was positive. The same copying rate produced mean peaks
  from .177 to .254, much larger than ZL's peak. A low baseline probability
  of matching makes the same number of added matches a larger relative rise.
- **Post-observation.** I had seen the first eight comparison rows through
  D2 when the coordinator requested a second gate. The separate plan at
  `e5ec06f3` fixes the rate search. The coordinator later required at least
  three passing manuscripts for this comparison. All fitted means were
  within .0003 of .053 on separate calibration shuffles. The rates were
  held fixed for testing on the original bases. H1 came closest with 15
  detections in 20 trials. ZL itself sits just above the .05 cutoff, so
  even small fluctuations can prevent 16 detections. This gate cannot
  support a claim of specificity.

See [both pass lists and attained effects](comparison.md),
[all original trials](trials.md) and [all calibration and validation trials](matched.md).

## Measurement and limits

The [full table](tables.md) uses T389 item 6 unchanged. At a lower word's
start, take the upper word covering that position, using letter counts and
a unit space. Compare the initial with that upper word and with neighbors.
A positive requires central z of at least 4 and a central O/E at least .05
above the average two words either side. Widths approximate physical position.
The original T652 split filter removes some initial fragments. Its retained
blocks, first flags, initials, line counts and source hashes all matched.
See [T652's sources](../t652/sources.md) for shared works and automatic readings.

The intervals are percentile intervals from 2,000 whole-page resamples.
Each uses exact stratum expectations and resamples the page totals jointly
across offsets. They describe page variation. Transcription uncertainty,
scribe attribution and visual alignment are outside them. The original
point estimates use seeded shuffles. [F464](../t414/part3_intervals.md)
also found ZL's peak sensitive to which quires are included.

## Reproduction

Use the T652 inputs, Python with NumPy and the local C++ compiler on macOS.
Run from the worktree root. The commands compare all generated tables with
their saved copies. Recompile the local helper before using it.

```sh
DATA=~/Source/voynich-log/dl
REPO=~/Source/voynich-research
PY=~/Source/negative-mass/.venv/bin/python3
OUT=results/t694
LIB="$(mktemp -d)/t694.dylib"
nice -n 10 /usr/bin/clang++ -O3 -std=c++17 -dynamiclib scripts/t694_batch.cpp -o "$LIB"
run_echo() {
    script="$1"
    shift
    nice -n 10 "$PY" -I -B "scripts/t694_$script.py" "$REPO" "$DATA/bible" scripts "$DATA" "$@"
}
run_echo echo reference | diff -u "$OUT/reference.md" -
run_echo echo plant | diff -u "$OUT/plant.txt" -
run_echo echo gate "$LIB" | diff -u "$OUT/trials.md" -
run_echo echo freeze | diff -u "$OUT/gate.md" -
run_echo echo score | diff -u "$OUT/tables.md" -
run_echo match match "$LIB" | diff -u "$OUT/matched.md" -
run_echo summary | diff -u "$OUT/comparison.md" -
run_echo classes | diff -u "$OUT/classes.md" -
nice -n 10 python3 -I -B scripts/t694_graph.py
```

The batched controls replay Python's permutation draws on common widths.
All five ratios, peak, z and call matched item 6 exactly on the toy and
the [first F1 plant](plant.txt). The calibration counts how often each pair
of slots met in those same permutations. Its peaks matched ordinary batch
scoring on the unplanted calibration bases. The class counts agreed with
T371 on a toy. Each deliberate fault below stopped its check.

| Arguments to run_echo | Fault |
|---|---|
| `echo inventory --mutate=adapter` | Dropped block |
| `echo fixture "$LIB" --mutate=stream` | Changed random stream |
| `echo fixture "$LIB" --mutate=cut` | Lowered gate |
| `echo score --mutate=freeze` | Changed frozen list |
| `match fixture "$LIB" --mutate=copy` | Altered initial |
| `match fixture "$LIB" --mutate=weight` | Lost assignment counts |
| `classes --fixture --mutate=partition` | Extra initial match |
