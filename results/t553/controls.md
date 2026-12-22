## T553 controls

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.

1. Every pair weight 1 against T535 B seed 610: lines byte-identical, layout byte-identical. With pair counts the text differs.
3. T518 classifier controls:
   - 1. Zattera's concordance, eight cells equal to the published counts: True (pass)
   - 2. T463's ZL3b regular shares (tokens/types): A 80.1/49.0, B 84.7/49.1 (pass)
   - 3. Shuffled floor: 28.5% against 86.6% (pass)

2. r 0:

| Section | Seed | Drift rho | p |
|---|---:|---:|---:|
| B | 730 | +0.029 | 0.219 |
| B | 731 | +0.015 | 0.358 |
| B | 732 | -0.004 | 0.527 |
| B | 733 | +0.007 | 0.353 |
| B | 734 | -0.011 | 0.627 |
| A | 730 | -0.023 | 0.721 |
| A | 731 | -0.004 | 0.502 |
| A | 732 | -0.037 | 0.861 |
| A | 733 | -0.047 | 0.910 |
| A | 734 | -0.035 | 0.871 |

No drift: True

4. Tables and reader:

| Arm | Section | Seed | Recovered | Shared | Entries with an edge changed | Draws | Stuck | Entries changed per quire |
|---|---|---:|---:|---:|---:|---:|---:|---|
| full | B | 730 | 99.54% | 0 | 0 | 168 | 39 | 18 14 15 15 14 17 16 20 |
| full | B | 731 | 99.57% | 0 | 0 | 168 | 29 | 18 20 18 16 18 15 18 16 |
| full | B | 732 | 99.46% | 0 | 0 | 168 | 43 | 14 14 16 17 17 15 14 18 |
| full | B | 733 | 99.51% | 0 | 0 | 168 | 31 | 14 16 18 17 19 16 18 19 |
| full | B | 734 | 99.44% | 0 | 0 | 168 | 32 | 17 15 18 17 17 19 17 16 |
| full | A | 730 | 99.42% | 0 | 0 | 210 | 47 | 18 14 15 15 14 17 16 20 18 16 |
| full | A | 731 | 99.41% | 0 | 0 | 210 | 37 | 18 20 18 16 18 15 18 16 16 18 |
| full | A | 732 | 99.32% | 0 | 0 | 210 | 53 | 14 14 16 17 17 15 14 18 16 16 |
| full | A | 733 | 99.47% | 0 | 0 | 210 | 41 | 14 16 18 17 19 16 18 19 15 17 |
| full | A | 734 | 99.45% | 0 | 0 | 210 | 41 | 17 15 18 17 17 19 17 16 17 16 |
| replace | B | 730 | 99.51% | 0 | 0 | 168 | 40 | 18 14 15 15 14 17 16 19 |
| replace | B | 731 | 99.51% | 0 | 0 | 168 | 29 | 18 20 18 16 18 15 18 16 |
| replace | B | 732 | 99.45% | 0 | 0 | 168 | 43 | 14 14 16 17 17 15 14 18 |
| replace | B | 733 | 99.46% | 0 | 0 | 168 | 38 | 14 16 18 17 19 16 16 14 |
| replace | B | 734 | 99.42% | 0 | 0 | 168 | 32 | 17 15 18 17 17 19 17 16 |
| replace | A | 730 | 99.44% | 0 | 0 | 210 | 49 | 18 14 15 15 14 17 16 19 17 16 |
| replace | A | 731 | 99.33% | 0 | 0 | 210 | 37 | 18 20 18 16 18 15 18 16 16 18 |
| replace | A | 732 | 99.28% | 0 | 0 | 210 | 53 | 14 14 16 17 17 15 14 18 16 16 |
| replace | A | 733 | 99.37% | 0 | 0 | 210 | 47 | 14 16 18 17 19 16 16 14 17 16 |
| replace | A | 734 | 99.35% | 0 | 0 | 210 | 41 | 17 15 18 17 17 19 17 16 17 16 |

Controls pass on the verdict texts: True
