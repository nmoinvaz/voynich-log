# T626 · The IT2a shuffle check stopped the replication

**Control failed.** The T619 plume contrasts reproduced in both readings. ZL reproduced
the T611 counts and T586 statistic. The unchanged T611 check stopped on the IT2a
shuffle sample. No IT2a opening shares, paragraph split or T586 comparison are reported.
This leaves the replication unanswered. See the [control table](t626.md) and
[registered mapping and rule](plan.md).

| IT2a pooled control | Layouts |
|---|---:|
| Shuffled | 200 |
| Required inside two SDs | 190 |
| Observed inside | 188 |

## Why the gate is noisy

The [post-failure diagnostic](diagnostic-plan.md) uses only line compositions. The number
of y-words that open shuffled lines is a sum of independent indicator variables with
different probabilities. Convolving their distributions gives the probability of landing
inside the interval from this run. A binomial calculation then gives the chance that a
batch of shuffled layouts would miss the gate. This calculation assumes independent
uniform choices within lines and conditions on the realized reference interval.

| Event | Conditional probability |
|---|---:|
| One shuffle inside | 95.52% |
| Batch fails the gate | 28.69% |
| Batch has at most the observed number inside | 18.90% |

A correct shuffle can therefore fail fairly often. This diagnosis does not establish
that the implementation is correct or alter the decision. The [calculation](calibration.md)
uses floating-point arithmetic. The check shares the line parser and glyph definitions
with T611 but uses no simulated draws. Its mass, mean and variance matched their
analytical values. Changing a coefficient sign failed the toy check.

## Reproduce

From a voynich-log worktree with the standard data locations and NumPy installed,
the first command intentionally exits nonzero after printing the controls. The second
runs the separate diagnostic. Reversing the mark with `--mutate=flip` stops the first
command at T619. Use `--mutate=sign` with the second to break its toy case.

```sh
nice -n 10 python3 -I -B scripts/t626_openings.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
nice -n 10 python3 -I -B scripts/t626_calibration.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
```
