# T652 · No prose witness met both opening thresholds

**Unusual by the registered rule.** Across 84,556 later lines, none of the 21 qualifying
manuscripts had both a letter opening at least 2.4 times as often as expected and another
opening at most 0.4 times as often, each five shuffle standard deviations from expectation.
The largest excess was 1.669 times expectation. This comparison applies to the sampled
prose works and editorial practices. It cannot establish how common the pattern is among
all medieval scribes.

[Plan](plan.md) · [Sources and rights](sources.md) · [Screen and split losses](candidates.md)
· [Opening counts and adjacent pairs](t652.md)

| Language | Witnesses | Later lines | Both thresholds |
|---|---:|---:|---:|
| French | 2 | 6,838 | 0 |
| German | 4 | 6,432 | 0 |
| Latin | 5 | 7,358 | 0 |
| Middle Dutch | 10 | 63,928 | 0 |
| Total | 21 | 84,556 | 0 |

## Which letters stand out

Only one later-line letter met the shortage rule. It occurred in Paris LL123, which also
gave the largest excess. The register includes formulaic administrative prose. Dates
and lists can remain embedded in the transcribed blocks. Removing it leaves the same
decision and four Latin witnesses.

| Manuscript | Initial | Observed | Expected | O/E | z |
|---|---|---:|---:|---:|---:|
| P1 | b | 14 | 56.198 | 0.249 | −7.306 |
| P1 | l | 194 | 116.214 | 1.669 | +10.882 |

Each expected count sums the within-line probabilities from [T632](../t632/t632.md).
Each z uses the square root of the sum of their Bernoulli variances. Only letters on
at least 100 words enter each group. First lines are a separate group. For example,
v in H1 reaches 2.484 times expectation on first lines. It does not enter the decision.

The secondary adjacent-line comparison ranged from 0.889 in V06 to 1.295 in D1.
[T586](../t586/t586.md) reported 0.39 and 0.58 for the two Voynich sections. Here the
denominator is exact for random order within a text block. T586 shuffled within pages.
Blocks can represent columns or paragraphs, so these comparisons differ in spatial scale.

## Blind selection and checks

The source list and masks were committed before screening. Commit `ba76eff` froze the
candidate report before the first observed run. Sorting initials within each filtered line
hides the opener while retaining the multiset used to test power. The split filter itself
uses word order to detect continuations. Every admitted witness recovered the two planted
letters on every trial. None of the within-line shuffles met the decision thresholds.

| Screen | Count |
|---|---:|
| Manuscripts screened | 36 |
| Passed power | 28 |
| Passed power but short | 7 |
| Passed power and length | 21 |
| Admitted shuffle detections | 0 / 420 |
| Admitted plants recovered | 420 / 420 |

All twelve previous witnesses are shown in the screen. F1, B2 and B3 qualify. L2, L4,
F2 and B1 recovered the plants in T641 but are too short here. Screening may favor
manuscripts with concentrated letter frequencies. Power for a planted pair does not
guarantee power for every letter.

The transcription conventions vary. Vienna expands abbreviations, normalizes i/j and
u/v and marks splits explicitly. Berlin links split fragments. Other collections
use the T641 vocabulary heuristic in addition to available marks. That heuristic can
remove genuine rare words and favor a subsequent word. The screen reports marked and
guessed exclusions per witness, as a fraction of all physical alphabetic lines for
the combined loss. T641 reported loss relative to later lines only. Empty lines, missing
paragraph starts and gaps can distort adjacency. Several Herne witnesses share scribes
or works and include automatic readings. Each manuscript receives one vote.

## Reproduction

Run from this worktree with NumPy installed, T641's original inputs and the pinned
[new files](SHA256SUMS) in the download cache. The observer first reconstructs the
complete screen and stops if it differs from the committed report.

```sh
nice -n 10 python3 -I -B scripts/t652_power.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl | diff -u results/t652/candidates.md -
nice -n 10 python3 -I -B scripts/t652_power.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl --observe | diff -u results/t652/t652.md -
nice -n 10 python3 -I -B scripts/t652_verify.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl
```

The observed report reproduced byte for byte. The separate verifier shared the cleaned
lines and accepted IDs. It recomputed all 420 later-line rows, every qualifying first-line
row, the verdict and the adjacent ratios with floating-point sums and an alternative
variance formula. All agreed at printed precision. T632's tables and the complete
T641 controls reproduced. Each deliberate error below stopped the corresponding check.

| Script | Option | Detected error |
|---|---|---|
| t652_power.py | `--mutate=order` | retained observed order |
| t652_power.py | `--mutate=limit` | admitted a short fixture |
| t652_power.py | `--mutate=split` | lost an explicit split link |
| t652_power.py | `--mutate=hash` | changed the checksum record |
| t652_verify.py | `--mutate=count` | changed one opening count |
