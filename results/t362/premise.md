## T362 premise: within-word vs across-word coupling of the two table parts

Blind EM split (up to 30 rounds); table = top 40 row parts and top 40 column parts by tokens; other parts pooled. Excess MI = MI minus the mean of 20 partner shuffles. R = across (word end, next word start, same line) / within (row part, column part).

| Text | Layout | Table covers | Within | Across | R | Blind split = true split |
|---|---|---:|---:|---:|---:|---:|
| Voynich | A | 67% | 0.4882 | 0.0912 | 0.19 | |
| Latin running s1 | A | 99% | 0.3665 | 0.2795 | 0.76 | 96% |
| Latin running s2 | A | 98% | 0.4341 | 0.2965 | 0.68 | 87% |
| Latin running s3 | A | 100% | 0.3614 | 0.3008 | 0.83 | 96% |
| Latin word-aligned s1 | A | 98% | 0.8727 | 0.2840 | 0.33 | 83% |
| Latin word-aligned s2 | A | 98% | 0.8509 | 0.2921 | 0.34 | 85% |
| Latin word-aligned s3 | A | 98% | 0.8549 | 0.2874 | 0.34 | 89% |
| Italian running s1 | A | 99% | 0.4140 | 0.3405 | 0.82 | 96% |
| Italian running s2 | A | 99% | 0.4218 | 0.3469 | 0.82 | 95% |
| Italian running s3 | A | 99% | 0.4488 | 0.4047 | 0.90 | 96% |
| Italian word-aligned s1 | A | 99% | 0.8192 | 0.3114 | 0.38 | 87% |
| Italian word-aligned s2 | A | 96% | 0.9052 | 0.2887 | 0.32 | 83% |
| Italian word-aligned s3 | A | 94% | 0.8645 | 0.2330 | 0.27 | 72% |
| German running s1 | A | 100% | 0.4370 | 0.3909 | 0.89 | 96% |
| German running s2 | A | 100% | 0.4588 | 0.4006 | 0.87 | 96% |
| German running s3 | A | 99% | 0.4064 | 0.3726 | 0.92 | 95% |
| German word-aligned s1 | A | 98% | 1.0040 | 0.2993 | 0.30 | 78% |
| German word-aligned s2 | A | 97% | 1.0731 | 0.3435 | 0.32 | 72% |
| German word-aligned s3 | A | 99% | 0.9042 | 0.3733 | 0.41 | 85% |
| **A: control R range** | | | | | 0.27 to 0.92 | |
| Voynich | B | 67% | 0.8134 | 0.1463 | 0.18 | |
| Latin running s1 | B | 100% | 0.3695 | 0.3273 | 0.89 | 96% |
| Latin running s2 | B | 100% | 0.3900 | 0.3326 | 0.85 | 92% |
| Latin running s3 | B | 100% | 0.3415 | 0.3004 | 0.88 | 97% |
| Latin word-aligned s1 | B | 99% | 0.7776 | 0.2794 | 0.36 | 86% |
| Latin word-aligned s2 | B | 97% | 0.8291 | 0.2445 | 0.29 | 82% |
| Latin word-aligned s3 | B | 96% | 0.7443 | 0.2302 | 0.31 | 83% |
| Italian running s1 | B | 100% | 0.4135 | 0.3635 | 0.88 | 97% |
| Italian running s2 | B | 100% | 0.4379 | 0.3861 | 0.88 | 96% |
| Italian running s3 | B | 99% | 0.4276 | 0.3410 | 0.80 | 94% |
| Italian word-aligned s1 | B | 96% | 0.9333 | 0.2789 | 0.30 | 81% |
| Italian word-aligned s2 | B | 97% | 1.0295 | 0.2610 | 0.25 | 78% |
| Italian word-aligned s3 | B | 97% | 0.9847 | 0.2918 | 0.30 | 77% |
| German running s1 | B | 100% | 0.4274 | 0.3557 | 0.83 | 95% |
| German running s2 | B | 100% | 0.4487 | 0.3834 | 0.85 | 93% |
| German running s3 | B | 100% | 0.4189 | 0.3804 | 0.91 | 98% |
| German word-aligned s1 | B | 94% | 1.0189 | 0.3140 | 0.31 | 70% |
| German word-aligned s2 | B | 98% | 0.8842 | 0.3131 | 0.35 | 80% |
| German word-aligned s3 | B | 98% | 0.9867 | 0.3128 | 0.32 | 81% |
| **B: control R range** | | | | | 0.25 to 0.91 | |

- Rule, fixed before the run: per layout, refuted as a square-table code of running or word-aligned text if Voynich R < half the lowest control R; consistent if within the control range (upper end x 1.5); else undecided.
- Verdict: A undecided, B undecided
