# T915 · Independent recount of T902

[Issue 518](https://github.com/nmoinvaz/voynich-log/issues/518). Written before any check ran.
No T902 code was opened. Only tag types and characters of the IVTFF files were surveyed.

## Inputs

`results/t902/plan.md` and `README.md` for the rule, and issue 505's rule text for the model. For the
terms they cite I use only plain reading: no T896 or T659 code. Python 3.10 standard library, one
process, below-normal priority, no random numbers. Data: `dl/ivtff/ZL3b-n.txt` and `IT2a-n.txt`,
sha256 as in `results/t847/sources.csv`. `results/t902/arms.csv`, `conditions.csv` and `verdict.csv`
are read only to compare.

## Rule as recounted

1. Pages. Page `$L` A or B, each reading by its own header. fRos is a page. Lines: P loci in file
   order, one page at a time.
2. Words. Remove `<!..>` comments, `<@..>` hand tags, `<%>` and `<$>`. Split at `.`, `,`, `<->`,
   `<~>` (a boundary holding `<->` or `<~>` is a drawing gap). `[a:b]` takes `a`. Braces `{}` are
   removed, content kept. A word is a nonempty run.
3. Units. `ch`, `sh`, the benches `cth ckh cph cfh` and a code `@NNN;` are one unit each. Every
   other character, including `?` and `'`, is one unit.
4. Paragraphs. A `<%>` line opens one, a `<$>` line closes it. A line with no open paragraph, or a
   `<%>` inside an open one, opens a new one. The opening line is a first line. First lines give no
   pair, as source or target, in any arm or in the model.
5. Core. Units without the first and last, joined by `.`. One- and two-unit words have the empty
   core, which is its own value.
6. Near-copy. Two words within one unit edit (insert, delete or substitute), identical words
   included. A pair of near-copy words is out of every arm and of the model.
7. Mid-line pair. Two neighboring words of a line, neither the first nor the last word of that
   line. Drawing gaps count.
8. Model. Per language, on all other pages' mid-line pairs: N pairs, n_a sources, n_b targets, n_ab
   pairs. V is the count of distinct target cores over all the language's pages.
   `P(b) = (n_b+.5)/(N+.5V)`, `P(b|a) = (n_ab+30 P(b))/(n_a+30)`, `s(a,b) = ln(P(b|a)/P(b))`.
9. Arms, pairs of cores (source, target), lines of two or more words only:
   - cross: last word of line L, first word of L+1, same paragraph.
   - skip: last word of L, first of L+2, all three lines in one paragraph, the middle any length.
   - first-second: first and second word of a line. penultimate-last: its last two words.
     A two-word line gives one pair, in both.
   - drawing (beside): neighboring words across a gap, on non-first lines of two or more words.
   - mid: the mid-line pairs themselves, scored the same way.
10. Score. Per page and arm with k >= 2 pairs: observed sum of `s`, minus the mean over exchanges of
    targets (`sum of all k*k scores / k`), and variance `sum(C^2)/(k-1)` with C the double-centred
    score matrix. A page with one pair is left out of the arm and of its denominator.
11. `e_L`: the mid arm's summed excess over its summed pairs, per language. `R = sum(excess) /
    sum(pairs x e_L of the page's language)`. `se = sqrt(sum variance)/denominator`, `z = sum(excess)/
    sqrt(sum variance)`. Rows: language all, A, B; variants main and near-copies kept.
12. Verdict as filed: refuted if in both readings R(cross) + 1.96 se < .3 and both line-edge arms
    have R >= .3 and z >= 2.576. `D = R(cross) - R(skip)` and `se_D` as in `conditions.csv`.

## Unstated steps

First convention is used. Each alternative is run alone and logged in `unstated.csv`. Reproduction
counts under the first convention, or one shown later to be T902's.

| # | Step | First convention | Alternative |
|---|---|---|---|
| U1 | Units | ch sh benches @NNN; atomic | no benches; single characters |
| U2 | Apostrophe in ligatures | a unit | dropped |
| U3 | Paragraph opening | implicit and `<%>` lines are first lines | only `<%>` lines |
| U4 | Pages of IT2a | IT2a's `$L` | ZL's `$L` |
| U5 | P loci | all P loci | drop suffix loci |
| U6 | Near-copy | distance 0 or 1 | distance 1 only |
| U7 | Edit distance on | units | characters |
| U8 | Cross and skip | both end lines have two or more words | one-word end lines kept |
| U9 | Exchange mean | all k*k targets | targets of other pairs only |
| U10 | `e_L` | pages with >= 2 mid pairs | all pages |
| U11 | Drawing arm | all neighbor pairs across a gap | mid-line pairs only |
| U12 | Alternative | first | second |

## Verdict rule

Supported if every decisive number reproduces: the eight rows of the README table (pairs exactly, R
and se to 2 decimals, z to 1 decimal). Refuted if one fails under every convention, with a concrete
case at file:line in `checks.csv`. Undecided if a check cannot run. Beside, not decisive: the A and B
rows, near-copies kept, drawing, `conditions.csv`, the verdict string. The gate's 500-trial plants are
not rerun: they draw from seeded generators of T902.

## Replay

```sh
python3 -I -B scripts/t915_recount.py ~/Source/voynich-log/dl results/t915
```

Two runs must give byte-identical tables.
