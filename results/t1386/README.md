# T1386: recount of T173

## Verdict

Supported, under the issue's tolerance rule with the number of shuffles T173 actually drew (5, not the 20 its task row states).

One deciding value fails under the narrower tolerance written in plan.md, which assumed 20 target draws. It is reported as failing in checks.csv, and the tolerance there is unchanged.

| Failing value | T173 | Recount (20 draws) | Tolerance in plan.md | Tolerance at 5 target draws |
|---|---:|---:|---:|---:|
| report dictionary B d=11 (results/t170_176.md, T173 section) | 0.1701 | 0.1256 | 0.0374 (fail) | passes (checks_target5.csv) |

The issue's formula is SE_target = own SE * sqrt(own draws / target draws). plan.md filled in 20 for the target draws before the code was read. A reader who holds the recount to plan.md's number instead would call it refuted on that one value. It is not in F175 or the issue's hypothesis.

With the reviewed code's own draws (5 shuffles, `random.Random(2)`), all 69 Voynich A and B values match to the last printed digit (reproduction_braces_kept.csv).

## Main values

| Language | Source | d=1 | d=2 | d=3 | d=10 | d=20 | mean 1-3 | mean 10-20 |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| A | T173 | +33% | +17% | +11% | +4% | -3% | 0.202 | -0.001 |
| A | recount | +30% | +17% | +9% | +4% | -2% | 0.187 | 0.006 |
| B | T173 | +22% | +31% | +22% | +22% | +9% | 0.250 | 0.116 |
| B | recount | +21% | +31% | +21% | +22% | +10% | 0.246 | 0.114 |

- A is copy-like under T173's rule (0.187 >= 2 * 0.006).
- B's ratio is 2.15 (T173: 2.2). B also passes the 2x rule. This call is not deciding.
- A's ratio prints `inf` in T173 because its mean 10-20 is just below 0. The 20-draw recount gets 0.0056 (SE 0.0025), so its ratio is a finite 33 (SE 16). It passes by the plan's rule for `inf`. The A ratio is unstable and should not be quoted as a number.

## Loader

The logged values come from the loader as committed, which keeps the letters inside `{...}`. It reproduces 69 of 69 values. Deleting them reproduces 11 of 69. So the committed loader is judged.

With the braced letters deleted, every value also passes, under both tolerances (checks_braces_deleted*.csv). No call changes.

## Blind pass

The first pass (blind/, committed before any T173 code was read) failed 6 values: A d=9, B d=1 (table, F175 and dictionary), B mean 1-3 and B d=8. It read every locus, including labels, and removed apostrophes. The reviewed code reads paragraph text only and drops such words. Both calls held.

## Unstated steps

Effects are in unstated.csv, one change at a time against the reviewed convention under its own 5 draws.

| Step | Reviewed convention (scripts/t130_133.py `zl_lines`, scripts/t170_176.py) | Printed values matched after changing it |
|---|---|---:|
| which loci | paragraph text only | 0 of 69 |
| apostrophes | the word is dropped | 4 of 69 |
| brace letters | kept | 11 of 69 |
| page names | `f<number><r or v>` only, so the Rosettes pages are left out | 41 of 69 |
| `<~>` | removed with no word break | 41 of 69 |
| number of shuffles | 5, task row says 20 | 14 of 69 at 20 draws |

Also unstated, and read the same way in the blind pass: `,` breaks a word, the first of two readings is taken, glyphs are the benched and gallows-bench groups plus single letters, "within one edit" includes identical words, word pairs run across lines, pairs are pooled over pages, and the shuffle runs within a page.

## Text slips

1. ~/Source/voynich-log/tasks.csv:174 says "(20 draws)". scripts/t170_176.py:105 draws 5 (`range(5)`).
2. results/t170_176.md:36-45, the T173 section, states neither the number of draws nor that only paragraph text is counted.

## Naibbe and Latin rows

Not deciding, and not blind: the text choices come from the reviewed code. At 5 draws all 58 values match exactly. At 20 draws one fails (Naibbe d=9: 0.064 against 0.005, tolerance 0.053). See controls.csv. Timm rows were taken as printed.

## What ran

Python 3.14, standard library, one process, `nice -n 10`, from the worktree root.

```
python3.14 -I -B scripts/t1386_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt results/t1386/blind        # exit 0
python3.14 -I -B scripts/t1386_reviewed.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt results/t1386             # exit 0
python3.14 -I -B scripts/t1386_controls.py ~/Source/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt \
    ~/Source/voynich-log/dl/bible/Latin.xml results/t170_176.md results/t1386/controls.csv                    # exit 0
```

Each was run twice. All 12 output files compare equal with `cmp`.

| Input | sha256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| naibbe_ciphertext.txt | 0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60 |
| Latin.xml | 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 |

While the T173 section was being read, the T174 to T176 sections of the same file were also shown. They were not used.
