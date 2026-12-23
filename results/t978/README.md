# T978 · independent recount of T949

**Supported, under T949's code convention.** Units, left-out pairs and V to 4 decimals reproduce
in all three cells, and each sd is within 2%. All 13 deciding checks pass. The rule's text alone
does not give the counts: two points had to come from T949's script.

| Measure | ZL3b B | IT2a B | ZL3b A |
|---|---:|---:|---:|
| units | 5,281 | 5,095 | 1,715 |
| deletion pairs left out | 443 | 387 | 253 |
| V, recount | +.0038 | -.0004 | +.0061 |
| sd, recount | .006395 | .006478 | .012071 |
| sd, T949 | .00628 | .00654 | .01204 |
| sd difference | +1.8% | -0.9% | +0.3% |
| p, two-sided, recount | .550 | .953 | .613 |
| \|V\| + 1.96 sd | .016 | .013 | .030 |

To 5 decimals, X, the placebo mean and V also match, as do the units, V and V-without of every
dropped glyph.

## First pass

The script written before reading T949's code did not reproduce.

| First pass | ZL3b B | IT2a B | ZL3b A |
|---|---:|---:|---:|
| units | 5,344 | 5,155 | 1,730 |
| deletion pairs left out | 376 | 327 | 235 |
| V | +.0003 | -.0032 | +.0024 |
| sd | .006390 | .006515 | .012118 |
| \|V\| + 1.96 sd | .013 | .016 | .026 |

T949's finding holds under either pass: both B cells stay under .025.

## Unstated steps

Counts are units/left out/V in ZL3b B, IT2a B and ZL3b A order, with one step switched back to the
first pass and the rest at T949's convention. T949's convention gives 5,281/443/+.0038,
5,095/387/-.0004 and 1,715/253/+.0061.

| Step | T949 convention | First pass | Effect of switching back |
|---|---|---|---|
| Count of the dropped glyph g in a placebo pair | A has as many as L, B as many as S | any k in A, k-1 in B | 5,347/377/-.0002, 5,155/327/-.0032, 1,731/237/+.0022 |
| Apostrophe in a word, as in `{c'y}` | removed | kept, so never a form | 5,277/443/+.0043, unchanged, 1,714/251/+.0065 (37 lines) |
| Blank inside the locus text | splits words | ignored | none |
| Tags other than `<!> <-> <~> <%> <$>` | kept in the word | removed | none |
| Bracket with no colon | kept in the word | brackets removed | none |
| Where `<%>` is looked for | raw text | text without comments | none |

Both passes also took these, so they were not switched: n counts slot words of the page only; a
pair reached by deleting at two places counts once; only the match key caps n at 4; V is the mean
over units pooled across pages; sd has ddof 0.

**Count of g.** The rule says pairs are "matched ... on the count of the dropped glyph g (A has one
more than B)". The first pass read this as the parenthesis alone. "Matched on" more naturally means
equal to the unit's counts, which is what T949 does. The plan named this second reading before any
run.

**Apostrophe.** T949's plan says "A word that is not all `a-z` keeps its slot and is never a
form". The script removes `'` before that test, so `c'y` is the form `cy`. Read literally, the plan
gives ZL3b B 5,277 units and V = +.0043, and the recount would then fail on ZL3b. It is treated
here as an unstated parse step. IT2a is not affected.

## How independent

`scripts/t978_recount.py` was written from T949's README and plan and the rule and comments on
#552. It was committed at 5a32d4e7, and its outputs at 3ab4bcad, before T949's script and JSON were
read. The README's headline numbers were already visible, so their match is not blind. The script
was not changed after that commit.

`scripts/t978_compare.py` imports the recount, sets T949's two conventions and the four that change
nothing, redraws the 10,000 shuffles with the planned seed, and compares with `score.json` and the
README. With the switches set to the first pass it rebuilds the recount's 279 page rows. A mutant
whose placebo pool keeps the deletion pairs fails all 9 count and V comparisons.

## Checks

[checks.csv](checks.csv) lists every comparison. No deciding check fails. The failing rows are all
first-pass rows, marked `decides = no`, with each page or value as `file:line`.

## Not recomputed

T949's gate, natural control and Timm texts.

## Files

* [plan.md](plan.md)
* [cells.csv](cells.csv), [pages.csv](pages.csv), [glyphs.csv](glyphs.csv),
  [exact_count_reading.csv](exact_count_reading.csv), [inputs.csv](inputs.csv): first pass
* [code_reading.csv](code_reading.csv), [unstated.csv](unstated.csv), [checks.csv](checks.csv):
  comparison

Input digests match `results/t442/sources.md`.

## Replay

Python 3.10 standard library, one process. `DL` is the folder of transcriptions.

```
python3 -I -B scripts/t978_recount.py DL/ivtff results/t978
python3 -I -B scripts/t978_compare.py DL/ivtff results/t978 results/t949/score.json results/t978
```

Each stage was run twice. The CSVs are byte-identical. All four runs exit 0.

No decoding of the manuscript was attempted.
