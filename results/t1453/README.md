# T1453: recount of T413d (page head as a display line)

## Verdict: supported

Judged under the reviewed code's conventions, all 141 deciding rows of checks.csv pass: page counts, levels,
differences, null means, p values, control outcomes, calls for A and B, and F440's copies. A replay in own
code with the reviewed seeds (413, 4134) gives all 112 table values at the printed digit (replay.txt).

The logged loader is the committed one. It keeps the letters inside {...}, and neither it nor the script has
changed since T413d was logged, so there is no second set of values to report.

## Two limits on the support

Both are exploratory, measured after the results.

1. **ZL B depends on leaving out fRos.** The report says nothing about it. The script's page-name pattern
   drops fRos. With it, ZL B has 73 pages and m1 p is .0086, over the .005 bar (sensitivity.csv). m2 p is
   .058, so B would read "undecided" instead of "supported". A is unaffected.
2. **The Latin control passes by less than its draw noise.** Latin A m2 p is .0518 over 200,000 draws
   against a bar of .05 (logged .0524, this recount .060 over 5,000). The standard error at 5,000 draws is
   .0031, so roughly 3 seeds in 10 would give control-failed. Under the reviewed conventions ZL B m1 p is
   .0041 over 200,000 draws.

## Blind pass

blind.log, committed before the code was read. Page counts matched except ZL B (73, the extra page is fRos).
A was supported as logged. ZL B m1 p was .0094, so the blind reading did not support B. Latin, planted and
level columns differ through the conventions in unstated.csv.

Sources read before that commit: the issue, t413d.md, T413's task row, F440 and the docstring of
scripts/t413d_page_head.py (docstring only). The docstring was needed because the report does not state the
rule fully.

## Failing row

One, not deciding.

| Row | Claim | Recount | Where |
|---|---:|---:|---|
| F440 ZL heads | 709 | 712 | findings.csv:441 |

The 712 counts lines that start a paragraph by <%> or by the @ locus marker. Counting <%> lines on pages
with a language gives 709 (checked after the results; the row is left failing).

## Unstated steps

unstated.csv. The ones that move a call or a printed value are the page-name pattern, the Latin cleaning and
planting, the word filter and the level columns.

## Text slips

- results/t413d/t413d.md:3 and scripts/t413d_page_head.py:9: "Pages with 2+ paragraphs of 2+ lines" leaves
  out two conditions the code applies. The page's first paragraph must have 2+ lines
  (scripts/t413d_page_head.py:42-43), and fRos is not read. The first changes no number here; the second does.
- results/t413d/t413d.md:5: the three level columns are not defined. Page head is a mean over pages, later
  heads and body are means over lines, so head minus later is not D (ZL B: .058 - .042 against D +.012).

## Runs

Python 3.14 standard library, one process, nice -n 10, -I -B. `DL` is the data folder of the main checkout.

| Command | Exit | Output |
|---|---:|---|
| scripts/t1453_recount.py DL results/t1453/blind.json | 0 | blind.json, blind.log |
| scripts/t1453_check.py DL results/t1453 | 0 | checks.csv, recount.json, check.log |
| scripts/t1453_explore.py DL results/t1453 | 0 | replay.txt, sensitivity.csv |

Each was run a second time into <scratch>; all seven outputs are byte-identical (cmp).
