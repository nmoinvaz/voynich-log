# T1315: independent recount of T404 (words split across line breaks)

**Verdict: supported.** 39 of 39 deciding checks match under the reviewed code's convention
(checks.csv). No concrete failing case. The two Latin rows were not run (out of scope).

| Row | Breaks | Joined | Null | Excess | z | T404 z |
|---|---:|---:|---:|---:|---:|---:|
| ZL A+B | 3311 | .0079 | .0082 | -.0003 | -0.23 | -0.1 |
| ZL A | 1323 | .0045 | .0051 | -.0006 | -0.31 | -0.3 |
| ZL B | 1988 | .0055 | .0065 | -.0010 | -0.56 | -0.6 |
| IT2a A+B | 3277 | .0058 | .0062 | -.0004 | -0.33 | -0.4 |
| IT2a A | 1304 | .0031 | .0051 | -.0020 | -1.14 | -1.2 |
| IT2a B | 1973 | .0025 | .0046 | -.0021 | -1.44 | -1.5 |

Break counts and joined shares match exactly. Null, excess and z are within tolerance.

ZL A+B z (-0.23 against -0.1, also F428's) passes only because the tolerance, fixed before the
counts, adds half of T404's last printed digit to 3 standard errors. Without it, those two checks
fail. Exploratory, chosen after seeing this: with the exact null mean in place of the drawn one the
z is -0.17. It is far from the z < 2 line either way.

## Blind first pass

With my own readings of the unstated steps (firstpass.txt, pushed before reading the code), 20 of
the 39 checks fail, starting with the break counts (ZL 3268 against 3311). The z values stay
between -1.43 and -0.11, so the outcome is the same. The exact numbers do not follow from T404's
report and task row alone: unstated.csv steps 1 to 3 and 9 are needed for the break counts.

## Unstated steps

unstated.csv lists 12, each with the reviewed code's convention and the effect of the other reading,
one at a time. The ones that matter most:

- Words with `?`, `@NNN;` or an apostrophe are dropped, so a neighbor becomes the line end.
- The mid-line vocabulary comes from the row's own section.
- Commas and drawing gaps separate words.

T190's code was not read: no scripts/t190* exists, and T404's script does not use one.

## Text slips

1. results/t404/t404.md:3: the null draws from non-paragraph-first lines only, excluding just the
   true next line (so line i itself can be drawn). The report says "from another line of the same
   page"; T404's tasks.csv row has "non-paragraph-first".
2. STRUCTURE.md:42: "a line's last word and the next line's first never join into an ordinary word"
   is false as worded: 26 of 3311 ZL breaks do (19 of 3277 in IT2a). They join no more often than
   re-paired ends.
3. findings.csv:429 (F428): "never splits a word" and "Each line ends on a whole word" go further
   than a no-excess result on joins that are mid-line words seen twice.

The "a 1% habit would show" claim in F428 and STRUCTURE.md:42 was not checked here; F1079 already
notes that only 10% was planted.

## Run

Python 3.14.7 on macOS (the issue names another runner), one process, nice -n 10, standard library.
From the repository root:

    nice -n 10 python3.14 -I -B scripts/t1315_recount.py > results/t1315/run.txt   # exit 0, 17 s
    nice -n 10 python3.14 -I -B scripts/t1315_recount.py blind                     # exit 0, 1 s

The first command was run twice; checks.csv, unstated.csv and run.txt were byte-identical (cmp).
The `blind` mode reproduces the numbers in firstpass.txt, which has different column spacing.
