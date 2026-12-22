# T925 · Independent recount of T919's T704 variant ii ZL A cell

Review task. Written before any count. I could commit nothing, so this file's
sha256 is recorded in README.md as the fixed point. Inputs read: results/t919/plan.md,
results/t919/README.md, results/t704/plan.md, results/t663/plan.md, and the ivtff folder.
I did not open t919_*, t704_*, t667_*, t663_* scripts or their tables before the recount.
Those scripts are opened only after the recount, to take the convention for each unstated step.

## Hypothesis

The cell T704 ii, ZL3b A (672 lines, 114 pages, 54 leaves, mean D +.083126, page 95%
+.008126 to +.158806, leaf 95% -.000033 to +.170522) follows from the stated rule.

## What would favor it over the strongest alternative

Strongest alternative: the numbers depend on parse choices the plans leave unstated, so a
reader following only the text gets other counts. Favoring outcome: my recount, using the first
plain reading of each unstated step, matches the line, page and leaf counts exactly, D to six
decimals, and the endpoints within Monte Carlo error. Where a plain reading misses, I take the
reviewed code's convention (read after the recount) and judge the numbers under it. That
second pass is labeled as such.

## What would refute it

Any decisive number that fails under the reviewed code's convention for each unstated step:
a count off by one or more lines, pages or leaves, D off at the sixth decimal, an endpoint
outside the draw error band, or a leaf lower end that is not within draw error of zero.
Report the failing case as file:line in checks.csv.

## Rule as I read it

Sample: ZL3b-n.txt pages with $L=A, text paragraph loci (P types) only, no labels, rings or
circle text. Block = the run of paragraph lines on a page. New paragraph at a `<%>` mark or
a locus marker `*` / `@`; paragraph ends at `<$>`, locus `=` or page change.
Words: split on `.`, drawing gap `<->`, and comma. Length = EVA glyph units, with
cth, ckh, cph, cfh, ch, sh as one unit each.
Eligible line: a continuing line (not the last line of its paragraph), first and last word
readable (no `?`), unreadable internal words omitted, at least four words after omission,
and the next line's opener readable.
Scale: population SD of all retained words on the eligible lines of variant i. Fixed for ii.
D per line: first length minus mean of the other lengths, divided by the SD.
Variant ii: drop the first line of each paragraph. Statistic: mean D over lines.
Page interval: 2,000 draws of whole pages with replacement, numpy default_rng(663), each draw
weighted by the page's eligible line count (sum D / sum lines), percentiles 2.5 and 97.5
with linear interpolation.
Leaf interval: the same, with blocks formed by grouping pages on their numeric folio
within section (f, digits, r or v, optional panel digits); fRos is its own block.

## Checks, in order

1. Controls on my own code: toy lines with known D; toy leaf grouping (f1r, f1v, f85r1, f85r2,
   fRos); bootstrap on a toy whose exact answer is known; singleton leaf equals page.
   Stop before the ZL cell if one fails.
2. Intermediate: the SD of variant i against T919's printed 1.579431390; variant i counts and
   mean against intervals.csv (813 lines, +.181445). Variant i is a bridge check, not decisive.
3. Decisive: the eight numbers above for variant ii.
4. Draw error: repeat each interval over 400 seeds of 2,000 draws. An endpoint passes when it is within
   3 SE of that spread of the printed value. I also run 1,000,000 draws to see the sampling-limit value.
5. Leaf lower end within draw error of zero: |value| below 3 SE.

## Decision

supported: every decisive number reproduces, leaf lower end within draw error of zero.
refuted: one fails under the reviewed code's reading of unstated steps, with a concrete case.
undecided: a check cannot run. An unstated step is a plan defect to list, not a failing check.
Anything chosen after seeing results is labeled exploratory.
