# T1283: independent recount of T328 (finding F337)

## Verdict: refuted, by the fixed rule

Five deciding values fail. All are draw-based, and none of them moves a gap z across either reference.
The tolerances were fixed in plan.md before any count and have not been changed.

| Failing value | T328 | Recount | Allowed | Where |
|---|---:|---:|---|---|
| ZL space 5th pct | 6.57 | 7.091 | +/- 0.354 | results/t328.md:8, findings.csv:338 |
| ZL space median | 9.10 | 9.584 | +/- 0.433 | results/t328.md:8, findings.csv:338 |
| ZL gap same-glyph O/E | 0.98 | 0.97 | exact | results/t328.md:7, findings.csv:338 |
| ZL space same-glyph O/E | 0.54 | 0.55 | exact | results/t328.md:8, findings.csv:338 |
| IT gap same-glyph O/E | 0.93 | 0.92 | exact | results/t328_it2a.md:7, findings.csv:338 |

The other 16 deciding values pass, including every count, both gap z scores, both control passes and the
ZL verdict. checks.csv also has one non-deciding failure: IT break O/E, 0.87 against 0.88.

### Why the tolerances were too tight

These notes are exploratory. They were made after the results and do not change the verdict.

- T328's own script, rerun unchanged, reproduces both reports byte for byte.
- O/E under the code's convention is a mean of 200 shuffles, so it carries noise. The plan wrongly set
  it to exact. The exact shuffle expectations are: ZL gap .976, IT gap .926, ZL space .545.
  T328 and the recount sit on opposite sides of a rounding edge.
- Over ten more seeds the ZL space median is 9.15 to 9.43 and the 5th pct 6.41 to 7.25.
  The fixed bound of 3 SE covers noise in the recount only, not in T328's value.

## What the line-break reference rests on (exploratory)

The plan's rule does not say what to do when a page has too few line breaks to match its gap pairs.
The code borrows pairs of the other right-last flag, then repeats pairs (t328_gap_junction.py:80-81).
In ZL, 99 of 732 matched break pairs have the wrong flag and 80 are repeats. In IT it is 94 and 97 of 769.
Copies of a pair add to the observed MI, and the shuffle separates them, so repeats lift the break z.

| Break sample | ZL size | ZL median / 95th | IT size | IT median / 95th |
|---|---:|---:|---:|---:|
| T328's rule (flag fallback and repeats) | 732 | 2.01 / 3.27 | 769 | 1.17 / 2.67 |
| repeats only | 633 | 1.34 / 2.51 | 675 | 0.78 / 1.94 |
| flag fallback only | 652 | 0.53 / 1.81 | 672 | -0.21 / 0.83 |
| neither | 553 | -0.31 / 0.81 | 578 | -0.81 / 0.27 |

With neither, the gap z (ZL 1.63, IT 1.02 in the recount) is above the break 95th pct and below the space
5th pct in both files. T328's own rule would then return undecided, not refuted.
The whole line-break pool on gap pages has z -0.70 (ZL) and -0.80 (IT) over 100,000 shuffles.
So the "median 2.0, 95th pct 3.4" for a line break is mostly made by the resampling.
The smaller samples are not size-matched, which is the price of the last row.

The gap z over 100,000 shuffles is 1.50 (ZL) and 1.02 (IT). T328 printed 1.31 and 1.18.

## Blind first pass

Committed before any T328 code was opened (b3ca8982, results/t1283/blind/). It gave gap pairs ZL 733 and
IT 759, gap z 1.66 and 1.29, ZL space 6.45 / 9.11, and undecided in both files.
The count differences come from the word filter. The verdict difference comes from the short-cell rule.
A 10-shuffle, 3-sample timing run preceded it; the plan and script rules were not changed after it.

## Unstated steps

See unstated.csv.

## Text slips in T328's files

1. scripts/t328_gap_junction.py:75: the docstring says each sample pair has the same page and right-last
   flag, without replacement while the page has enough. Lines 80-81 also borrow the other flag.
2. results/t328.md:3 and results/t328_it2a.md:3 call the samples "matched" and tasks.csv:329 says "matched
   to the gap pairs by page and right-last flag". About one break pair in four is a repeat or has the wrong flag.
3. findings.csv:338: result_file names only results/t328.md. The IT2a numbers are in results/t328_it2a.md.

## What ran

Python 3.14 standard library, `nice -n 10`, one process, macOS. The issue names surface-laptop-4; this ran
on a Mac. Data: ~/Source/voynich-log/dl/ivtff, byte-identical to the two files T328 read.
Each command is `nice -n 10 python3.14 -I -B` followed by the line below. All exited 0.

    scripts/t1283_recount.py results/t1283/blind                 (twice, outputs identical by cmp)
    scripts/t1283_convention.py results/t1283/run1/counts.json
    scripts/t1283_convention.py results/t1283/run2/counts.json   (cmp with run1: identical)
    scripts/t1283_convention.py results/t1283/effects/NAME.json NAME   (words para tilde topup oe sd pct)
    scripts/t1283_checks.py results/t1283/run1/counts.json results/t1283/checks.csv
    scripts/t1283_explore.py results/t1283/explore.json
    scripts/t1283_explore2.py results/t1283/explore2.json
    scripts/t328_gap_junction.py ~/Source/voynich-research - - - voynich_20261028/data/FILE.txt OUT.md

Not run: the 50-shuffle smoke values (1.67, ~10, ~2.5, 1.17); they decide nothing.
