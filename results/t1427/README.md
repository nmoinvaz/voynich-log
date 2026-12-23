# T1427: recount of T086 (gallows at paragraph starts, F084)

**Verdict: refuted.** T086's values do not follow from its stated rule. The task row (`tasks.csv:87`)
counts words starting with p, t, k or f. The script (`scripts/t086_087_line_shape.py:12`) also counts
the benched gallows cph, cth, ckh and cfh.

Concrete case: `cthres`, a mid-line word at `ZL3b-n.txt:24` (f1r.1), starts with c. T086 counts it as
a gallows start. There are 642 such mid-line words in A (`cases.csv`).

The headline holds either way: paragraph-initial words start with a gallows far more often (82%, 87%)
than other words (at most 9% with p, t, k, f, 14% with the benched forms).

## Failing values

The judged reading is the stated p, t, k, f rule, with the reviewed code's choices for every unstated
step.

| Value | T086 | Recount: p, t, k, f | Recount: benched too |
|---|---:|---:|---:|
| A mid-line share | 14% | 7% (681 of 9,675) | 14% (1,323 of 9,675) |
| B other line starts | 10% | 9% (189 of 2,000) | 10% (195 of 2,000) |
| F084 other-line-start range | 8-10% | 8-9% | 8-10% |
| F084 mid-line range | 6-14% | 6-7% | 6-14% |
| A other line starts below mid-line | yes | no (7.8% vs 7.0%) | yes (8.2% vs 13.7%) |

So F084's "Other line starts avoid gallows even more than mid-line in A" is false for p, t, k, f. It
rests on the benched gallows.

## Values that hold

| Value | A | B |
|---|---:|---:|
| Paragraphs | 234 | 467 |
| Paragraph-start gallows share | 82% | 87% |
| Other line starts | 1,323 | 2,000 |
| Other line start share | 8% | fails, above |
| Mid-line share | fails, above | 6% |

With the benched gallows counted, every T086 value matches to the last printed digit. T086's own script,
run after the blind counts were pushed, reproduces its table with no difference. F084's caveat values
from T785 (rare glyphs kept) do not decide the verdict. B's 87% holds either way. A's 83% needs the
benched gallows; with p, t, k, f it reads 82%.

If "gallows" is read to include the benched forms, the verdict would be supported. The task row, the
issue and this plan all name p, t, k, f, so that step is not unstated.

## Blind pass

| Group | Paragraph starts | Other line starts | Mid-line |
|---|---:|---:|---:|
| A | 82% of 234 | 8% of 1,323 | 7% of 9,780 |
| B | 86% of 479 | 9% of 1,999 | 6% of 20,710 |

## Unstated steps

Each step is toggled alone, from the reviewed code's choice to the blind one, under p, t, k, f. Exact
counts are in `unstated.csv`.

| Step | Blind | Reviewed code | Effect of the code's choice |
|---|---|---|---|
| Page names | every page with `$L` | `f<number><r or v>` only | B line starts 192/2,011 to 189/2,000; B mid-line loses 26 words |
| Locus indicator before P | any | one of `@+*=~&` or none | none |
| Where `<%>` marks a paragraph | anywhere on the line | line start only | B paragraphs 475 to 467 |
| Letters inside `{...}` | kept | deleted | paragraph starts round 81% to 82% (A) and 86% to 87% (B) |
| `<~>` drawing break | splits words | joins words | 6 B mid-line words |
| Apostrophe | removed | word dropped | at most 14 words in a cell |
| Words with `?` or `@nnn;` | kept | dropped | A mid-line 9,765 to 9,675; B 20,673 to 20,572 |

T086's parser deletes the letters inside `{...}`. It is unchanged since it was logged, so the logged-era
and committed loaders are the same. With braces kept and benched gallows counted, B paragraph starts
read 86% (403 of 467) instead of 87% (`variants.csv`).

## Commands

Python 3.14.10, standard library only, `nice -n 10`, one process, Mac mini. The issue names
surface-laptop-4 and Python 3.10; the coordinator moved the run.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1427_recount.py > results/t1427/counts.csv` | 0 |
| the same, piped to `cmp - results/t1427/counts.csv` | 0 |
| `python3.14 -I -B scripts/t1427_judge.py <scratch>/1` | 0 |
| `python3.14 -I -B scripts/t1427_judge.py <scratch>/2` | 0 |
| `cmp` of the four CSV files from the two runs | 0 |
| `python3.14 -I -B scripts/t086_087_line_shape.py ~/Source/voynich-research - - ~/Source/voynich-log/dl` | 0 |
| `diff` of its first four lines and those of `results/t086_087.md` | 0 |

Data: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`, sha256 `bf5b6d4a...ccafc`. The copy T086's script
reads under `~/Source/voynich-research` has the same hash.

## Independence

- Before the blind counts were pushed: the issue, `results/t086_087.md` lines 1-4, T086's row in
  `tasks.csv`, F084, and the head of the ZL3b file. To find where the T086 section ends, the first 24
  characters of each line of `results/t086_087.md` were printed.
- Earlier tasks had exposed this runner to `vx.py`, which T086's script imports, and to `zl_lines`,
  `scorecard.py`, `mx.py`, `t156_161.py`, `t170_176.py`, `t162_169.py`, `t130_133.py`, `t184_192.py`,
  `t193_200.py`, `t082_herbal_ab.py`, `t083_ab_bimodal.py`, `t201_205.py` and `t252_joins.py`. None
  was opened for this task before the push. No memory of T086's script.

## Text slips in T086's files

1. `scripts/t086_087_line_shape.py:12` counts eight gallows; `tasks.csv:87` states four.
2. `findings.csv:85` and `results/t086_087.md:1` say "gallows" without saying benched forms count.

Suggested fix for F084: name the set, "p, t, k, f or a benched gallows (cph, cth, ckh, cfh)".

No decoding of the manuscript was attempted.
