# T1396 · Continuity within leaves and across openings

**Recount supported. F199 remains undecided.** Both mean divergences
are lower within leaves, but neither permutation p is below .01.
This comparison cannot rank page orders or establish equal continuity.
All deciding values reproduce at their published precision.

| Layout | Leaf turns | Leaf JS | Opening turns | Opening JS | Leaf minus opening | p |
|---|---:|---:|---:|---:|---:|---:|
| A | 51 | .812071 | 37 | .838461 | −.026389 | .116883 |
| B | 35 | .803210 | 23 | .808595 | −.005386 | .855145 |

[Checks by value](checks.csv) · [Turn list](keep/turns.csv) ·
[Paragraph lengths](keep/paragraphs.csv) · [Plan](plan.md)

## Text slips and scope

The question, hypothesis and rule rotate by one row across
`tasks.csv:198–201`. The reported measurements and findings follow
the section numbers. The table maps the affected rows at base
`0c88d19bd71d88aba9b17b91d31f98f5afb0b172`.

| Subject | Rule in tasks.csv | Section in results/t193_200.md | Finding in findings.csv |
|---|---|---|---|
| Leaf and opening | T197, line 198 | T200, lines 36–41 | F199 under T200, line 200 |
| Label openings | T198, line 199 | T197, line 43 | F200 under T197, line 201 |
| Zodiac reuse | T199, line 200 | T198, line 50 | F201 under T198, line 202 |
| Second words | T200, line 201 | T199, line 61 | F202 under T199, line 203 |

Only the first row is scored. The parent T196 counts and observed JS
are diagnostics. Its independent random comparison and Latin control
are outside scope. No numerical slips were found.

* “Last” and “first” in `tasks.csv:197` mean the last and first
  **qualifying** paragraphs in `scripts/t193_200.py:67–74`.
  At f29v the actual last paragraph has 16 words. The preceding
  38-word paragraph supplies the turn to f30r.
* “Next recto” in `results/t193_200.md:36` refers to adjacent headers,
  with no check for consecutive folio numbers
  (`scripts/t193_200.py:98–100`). The three gaps are f11v to f13r,
  f96v to f99r and f108v to f111r. See `keep/turns.csv:23,93,160`.
* “No stronger” in `findings.csv:200` is an inconclusive test.
  Both observed differences favor within-leaf similarity.

## Unstated steps and effects

[Full source audit](unstated.csv) · [One change at a time](conventions.csv)

| Step | Reviewed convention | Effect |
|---|---|---|
| Page order | Take neighbors in global header order before testing language and eligibility. | Restricting to each layout first would create 12 extra A and 13 extra B turns. |
| Parsing | Keep the first alternative and brace letters, split at commas, dots and `<->`, strip other tags and reject unreadable tokens. | Removing brace letters changes all four JS means. |
| Paragraphs | Start at page change or an explicit start. Apply the 20-word minimum before selecting endpoints. | One A and six B turns use interior paragraphs. Four B leaf turns would disappear using literal boundaries. |
| Labels | Require bare numeric folio-side identifiers. Same-number recto to verso gives a leaf. Verso to recto gives an opening. | Panel suffixes and other excluded turns leave 13 A and 10 B parent pairs outside the permutation. |
| Statistic | Use equal-weight Jensen–Shannon divergence in bits on relative word frequencies. Average turns equally. | The parent means match independently of the split. |
| Randomization | Concatenate leaves then openings. Shuffle in place, resetting seed 4 per layout. Keep group sizes fixed. | The published draw count and both p values reproduce. |

The independent implementation computes JS as the entropy of the
equal mixture minus the average of the two entropies. Whole word
strings preserve equality under the source's lossless glyph splitting.
No smoothing or square root is applied.

**The target ran 1,000 permutations per layout**, confirmed at
`scripts/t193_200.py:102–105`. The two-sided tail includes ties.
Add one to both the extreme count and draw count.

| Layout | Extreme draws | Corrected p | Report | F199 | Each SE | Report tolerance | F199 tolerance |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 116 | 117/1001 | .117 | .12 | .010160 | .057972 | .062472 |
| B | 855 | 856/1001 | .855 | .86 | .011130 | .063460 | .067960 |

Counts and calls must agree exactly. The means must match when rounded
to three decimals. For p, use half the final printed unit plus four
times the root sum of the two squared simulation errors. Both draw
counts are equal, so both errors use sqrt(p(1−p)/1000). Neither tail
requires the pooled boundary rule. The unrounded p values determine
the result. [All draws](keep/permutations.csv)

## Independence and loader choice

I did not write the original study. Earlier work exposed the shared
paragraph loader and T194 in the same source file. I did not inspect
that file or its imports for this recount until the blind results were
committed. No original code was imported or run.

Plan `060805b2` was pushed before counting. Toy fixtures were committed
at `d1e03839` before scoring. The [blind pass](blind/summary.csv) at
`c30d1e2c` took neighbors within each layout, used literal paragraph
boundaries and allowed panel suffixes while requiring consecutive
folios for openings. Its matching opening counts mask different pairs.

| Pass | Layout | Parent n | Parent JS | Leaf n | Leaf JS | Opening n | Opening JS | p |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| Blind | A | 112 | .826 | 54 | .808 | 37 | .844 | .033 |
| Blind | B | 75 | .812 | 32 | .810 | 23 | .813 | .937 |
| Keep | A | 101 | .822 | 51 | .812 | 37 | .838 | .117 |
| Keep | B | 68 | .805 | 35 | .803 | 23 | .809 | .855 |
| Delete | A | 101 | .820 | 51 | .809 | 37 | .837 | .097 |
| Delete | B | 68 | .804 | 35 | .801 | 23 | .808 | .804 |

The [committed reading](keep/summary.csv) keeps letters inside braces
and reproduces all values. [Deleting them](discard/summary.csv)
preserves the group counts and the undecided call. The final column
of checks.csv gives the deletion result beside each comparison.

## Validation and reproduction

| Check | Passed | Failed |
|---|---:|---:|
| Deciding fields | 17 | 0 |
| Parent and draw-count diagnostics | 6 | 0 |
| Fixture and mutation pairs | 3 | 0 |
| Byte-identical generated CSVs | 13 | 0 |

Input is `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`
([digest](blind/input.csv)). Run from the repository root. Set
`PY` to a 3.10 interpreter. All calculations run serially with
the standard library. The audit table is manual.

```sh
set -e
data=~/Source/voynich-log/dl/ivtff
for file in scripts/t1396_*.py
do
    nice -n 10 "$PY" -I -S -B "$file" --verify
    code=0
    nice -n 10 "$PY" -I -S -B "$file" --mutate || code=$?
    test "$code" -eq 1
done
for pass in one two
do
    out=results/t1396/$pass
    nice -n 10 "$PY" -I -S -B scripts/t1396_blind.py "$data" "$out/blind"
    nice -n 10 "$PY" -I -S -B scripts/t1396_review.py "$data" "$out"
    nice -n 10 "$PY" -I -S -B scripts/t1396_checks.py "$data" "$out"
    for group in blind keep discard
    do
        diff -r "results/t1396/$group" "$out/$group"
    done
    cmp results/t1396/checks.csv "$out/checks.csv"
    cmp results/t1396/conventions.csv "$out/conventions.csv"
done
```
