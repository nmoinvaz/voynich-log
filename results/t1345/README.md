# T1345 · Recount of T690 by Davis hand

**Supported.** The manuscript values reproduce in both readings under
the reviewed conventions. No numerical check failed. T690's question
about a shared effect remains **undecided**. This recount excludes
gates, hand 5, A-1, pooled checks and size-matched page draws.
Item 7 is descriptive.

| [Checks](checks.csv) | Deciding | Diagnostic | Failed |
|---:|---:|---:|---:|
| 237 | 147 | 90 | 0 |

## Results

| Reading | Hand | Paragraphs | Lines | Words | Pairs | MI z | Same O/E | Same z | Item 2 positive | End-start R |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---:|
| ZL3b | 1 | 227 | 1477 | 10447 | 8970 | 31.9 | .72 | −7.1 | yes | .19 |
| ZL3b | 2 | 164 | 1227 | 10773 | 9546 | 65.7 | .74 | −6.5 | yes | .17 |
| ZL3b | 3 | 285 | 1100 | 10893 | 9793 | 71.6 | .83 | −4.3 | yes | .20 |
| IT2a | 1 | 244 | 1477 | 10349 | 8872 | 27.1 | .77 | −5.5 | yes | .18 |
| IT2a | 2 | 174 | 1228 | 10704 | 9476 | 57.2 | .81 | −4.9 | yes | .17 |
| IT2a | 3 | 290 | 1099 | 10775 | 9676 | 69.8 | .94 | −1.3 | no | .21 |

See [reviewed scores](review/summary.csv) rows 2–7 and the
[hand assignments](review/pages.csv). Item 2 requires both MI z ≥ 4
and same-glyph z ≤ −4. IT2a hand 3 misses the second threshold.
All three item 7 ratios fall inside their descriptive ranges in every
cell. Both readings describe the same manuscript.

## Independence and scope

I did not write T690 or T678. I found no previous display of their
code in the session commands I checked and recall none. I had worked
with related IVTFF loaders and glyph conventions. The base was
`780ec1219c9b2fcea7b8015ca25c2eb4a6a61c5c`. Before counting I used
issue #948, `results/t690/plan.md`, `results/t690/t690.md`,
`tasks.csv:691` and `findings.csv:800`.

I pushed the [plan](plan.md) at `e3fd6849` and committed the toy
checks at `608b859c` before scoring. I committed and pushed the
[blind results](blind/) at `b1f4f3a1` before opening T690's code or
scores. I did not run or import the original scripts. The blind pass
recovered every paragraph, line, word and junction count. It used a
different permutation and left item 7 unresolved because the permitted
records did not define the word split, table or ratio.

## Unstated steps and effects

The [full table](unstated.csv) includes source lines and measured
effects. [Sensitivity results](review/sensitivity.csv) cover all six
cells. In the example below only the null changes. Each row uses the
same ZL3b hand 1 observations.

| Permutation | MI z | Same O/E | Same z |
|---|---:|---:|---:|
| Blind whole words, internal positions | 58.45 | .631 | −8.24 |
| Only right words, internal positions | 39.01 | .585 | −10.21 |
| Also fix the second word | 30.57 | .625 | −8.98 |
| Also repair self-pairs | 31.89 | .724 | −7.13 |

| Step | Reviewed convention | Effect |
|---|---|---|
| Hand assignment | Each reading supplies its own hand and language | No page changes |
| Loci and paragraphs | Numeric P lines, readable tokens, page or explicit start | No retained row changes |
| Glyphs | Compound gallows, ch and sh before single letters | No change in observed counts |
| Item 2 | Fix left endpoints and the second and last target. Try up to 20 swaps per self-pair | No self-pairs remain |
| Standardization | Population SD and simulated mean equal count | Blind formulas agree |
| Word split | Refit the most frequent prefix and suffix combinations by cell | Resolves item 7 segmentation |
| Coverage | Keep top 40 parts per side, allowing empty suffixes | Other parts still contribute to MI |
| Item 7 | Use adjacent word parts. Divide excess MI by within-word excess MI | Resolves all three ratios |
| Profile null | Shuffle right parts globally 20 times per table using one stream per cell | Reproduces all stored ratios to floating precision |
| Profile calls | Use unrounded ratios and the language's widened intervals | Every component is in range |

## Text slips

- `findings.csv:800` (F799) gives “z 32 to 72 in both readings.”
  That rounded range applies to ZL3b. IT2a runs from 27 to 70.
  The detailed values in the same row agree with
  `results/t690/t690.md:11–13,49–51`. This is a prose error.
- `tasks.csv:691` specifies ZL hand headers. The code at
  `scripts/t690_hands.py:37–59` uses each reading's own headers,
  consistent with `results/t690/plan.md:13–14`. Both assignments
  yield byte-identical page counts on the inputs tested.

## Tolerances and checks

The check table includes each in-scope value in the plan, report,
detailed F799 figures and the six stored score summaries. Repeated
values have separate rows. The prose range is audited above. Counts
and calls require exact agreement. Rounded decimals and percentages
allow half the final printed unit. For draws the allowance also includes
four times the root sum of squared SEs as frozen in the plan.

T690 stores summary values without individual permutations. Both
SEs use the recount's empirical moments at the original draw counts,
with the respective unrounded estimates. For R the paired influence
is (R times the within-word null draw minus the across-word null draw)
divided by within-word excess. This retains denominator covariance.
Matching seeds reproduce the same streams. The combined allowance
uses the requested independent-run formula. Even without it the stored
MI z values differ by less than 5e−14, O/E agrees exactly and end-start
R differs by less than 6e−17.

The first checker treated leading-dot decimals in F799 as text. A
regression test now checks both decimal formats with the same tolerance.
No counts or tolerances changed.

## Reproduction

Python 3.10.21, standard library only, one serial calculation at nice 10.
Inputs were `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` and
`~/Source/voynich-log/dl/ivtff/IT2a-n.txt`. See [hashes](review/inputs.csv).
The shell uses jq to extract only the score fields needed for comparison.
All entry points passed --verify and exited 1 on --mutate. Both passes
and the checks reproduced byte for byte. From the repository root use
a fresh output directory.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
out=$(mktemp -d)
for script in scripts/t1345_*.py; do
    nice -n 10 python3 -I -B "$script" --verify
    result_code=0
    nice -n 10 python3 -I -B "$script" --mutate || result_code=$?
    test "$result_code" -eq 1
done
nice -n 10 python3 -I -B scripts/t1345_count.py "$data" "$out/blind"
nice -n 10 python3 -I -B scripts/t1345_review.py "$data" "$out/review"
jq -r '[.reading,.cell,.paragraphs,.lines,.words,.item2.n,.item2.mi_z,.item2.same_oe,.item2.same_z,.item2.pos,.item7.cov,.item7.within,.item7.R_es,.item7.R_ee,.item7.R_ss,.item7.call.R_es,.item7.call.R_ee,.item7.call.R_ss,.item7.verdict] | @tsv' results/t690/score_{ZL3b,IT2a}_{1,2,3}.json |
    nice -n 10 python3 -I -B scripts/t1345_checks.py "$out/review" "$out"
diff -r results/t1345/blind "$out/blind"
diff -r results/t1345/review "$out/review"
cmp results/t1345/checks.csv "$out/checks.csv"
```
