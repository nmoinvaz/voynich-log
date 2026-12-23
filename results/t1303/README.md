# T1303 · Independent recount of T659

**Supported under [#906](https://github.com/nmoinvaz/voynich-log/issues/906).**
Every deciding value reproduces. All 135 deciding rows and 61 diagnostic
rows in [checks.csv](checks.csv) passed. There are no failing rows.
T659's original classification remains **undecided**. The gap was
positive and above its equivalence band. This recount tests editorial
agreement, without establishing the accuracy or independence of the readings.

## Independence and scope

I did not write T659 or T653 and have no known prior exposure to their
code. I used the three allowed T659 reports and F738 at
`2d88f1af121accdacbd3e98a64376497873472b1` to freeze the
[plan](plan.md) at `f3619726`. I committed and pushed the
[blind pass](blind/summary.csv) at `4da77212` before inspecting the
reviewed implementation. I never ran or imported T659 or T653.
The blind pass used the cached GC conversion. The reviewed pass rebuilt
it from native GC2a and the pooled T442b mapping. The two ZL and IT
cache files were byte-identical to their archive counterparts.
See [input hashes](blind/inputs.csv) and [map hash](review/map.csv).

## Agreement and uncertainty

| Section | Paired | Last unanimous | First unanimous | Gap in points | Reviewed 95% interval |
|---|---:|---:|---:|---:|---:|
| A | 1,395 | 1,358 | 1,246 | +8.029 | 6.250 to 9.917 |
| B | 2,292 | 2,256 | 2,029 | +9.904 | 8.016 to 11.837 |
| Pooled | 3,687 | 3,614 | 3,275 | +9.194 | 7.860 to 10.555 |

[Reviewed counts](review/summary.csv), rows 2–4. Last and first refer
to the final glyph of the respective original word. Both words had
to be readable in every edition. The blind and reviewed line flags
were byte-identical. Every blind interval bound passed its own tolerance
before review. The reviewed bounds also match at printed precision.

| Bound | Published | Blind | Blind 3 SE | Reviewed | Reviewed 3 SE |
|---|---:|---:|---:|---:|---:|
| A low | 6.250 | 6.29313 | 0.12553 | 6.24978 | 0.15947 |
| A high | 9.917 | 9.80631 | 0.20014 | 9.91704 | 0.27307 |
| B low | 8.016 | 8.13002 | 0.16398 | 8.01639 | 0.18058 |
| B high | 11.837 | 11.69935 | 0.17213 | 11.83675 | 0.18162 |
| AB low | 7.860 | 7.87998 | 0.11500 | 7.85986 | 0.10537 |
| AB high | 10.555 | 10.50443 | 0.16128 | 10.55523 | 0.16802 |

Tolerances are three Monte Carlo standard errors in percentage points,
estimated separately by resampling the page-bootstrap estimates.
The [checks](checks.csv) use unrounded values. Exact counts require
equality. Other printed results use the stated decimal precision.

## Readable endings and suffixes

| Pooled measure | Count |
|---|---:|
| ZL paragraph inventory | 4,024 |
| Readable last words in all readings | 3,793 |
| Unanimous last glyphs | 3,719 |
| Unanimous m among endings with any m | 575 / 594 |
| Discrepant last words | 753 |
| Two readable adjacent tokens available in all three | 727 |
| Equal after joining two tokens in all three | 0 |
| Equal using one or two tokens independently | 352 |

The larger ending sample allows an unreadable first word. A matching
suffix alone does not establish why the complete readings differ.
The [secondary calculation](review/model.csv) reproduced all four
T375 denominators, excesses, changes and shuffle z scores. The centered
excess on unanimous lines was +0.14219 for ZL and +0.14418 for IT.

## Unstated steps and effects

The [full ledger](unstated.csv) distinguishes choices inherited from
earlier scripts from details stated in T659. It includes source lines
and effects. The table groups related checks.

| Step | Convention and measured effect |
|---|---|
| Inventory | Use ZL language, match P loci only. IT lacks f106r.29, which remains in inventory only. |
| Paths, markup and GC | Apply the pooled map to native units before whole-word filtering. No changed normalized token lists on the ZL inventory. |
| Glyphs, endpoints and joins | Compound units, right alignment and exact string intersection agree with the blind pass at every locus. |
| Pages and draws | Use first encounter order and one choices call per page sample. Repeated choice calls gave different bounds within tolerance. |
| Plant order | Alternate arms within each trial. This changed the last-arm maximum and both all-position extrema. |
| Replacement draws | Sample directly from a filtered list of unequal endings. This recovered the printed all-position extrema. |
| Plant rounding | Half-up rounding changed no selected sample size. Both arms passed every trial at every stage. |
| Initials | Compare pooled T654 totals. All three counts match. |
| Secondary line selection | ZL drops f84v.50, IT lacks f106r.29. Each original has 4,023 lines for different reasons. |
| Secondary positions and smoothing | Filter before positioning and add half a count per ending type. Full residuals reproduce the centered values. |
| Shuffle order | Include every repeated head, even those with zero weight. All four z scores match. |

[Control stages](review/plants.csv) run from blind conventions at 0
through interleaving at 1, filtered draws at 2 and half-up rounding at 3.
The [alignment audit](review/alignment.csv) compares original token lists
after readability filtering. See [loci.csv](review/loci.csv) rows 2339
and 3234 for the two exceptional lines.

## Text review

No numerical text slips found. One scope caveat applies to
`results/t659/tables.md:11` and `results/t659/README.md:71–72`.
The T654 inventory check in `scripts/t659_final.py:203–206` compares
pooled counts with the sums from `results/t654/tables.md:29,32`.
Matching totals alone cannot certify identical line IDs. I found no
evidence of an actual mismatch. F738 at `findings.csv:739` correctly
rounds the upper endpoint to 10.56.

## Reproduction

Run from the repository root using Python 3.10.21, standard library,
one process at nice 10. The shell uses jq to extract the existing GC
mapping. Only the recount scripts run. The controls use synthetic
fixtures, self-agreement and both replacement arms. The blind run
does not attempt the separate T375 model. Its smoothing and position
rules were checked after the blind commit.

```sh
set -e
dl=~/Source/voynich-log/dl
out=$(mktemp -d)
nice -n 10 python3 -I -B scripts/t1303_blind.py "$dl" "$out/blind"
jq -r '.GC | to_entries[] | [.key,.value] | @tsv' results/t442/t442b_tables.json |
  nice -n 10 python3 -I -B scripts/t1303_review.py "$dl" "$out/review"
nice -n 10 python3 -I -B scripts/t1303_checks.py "$out" "$dl"
diff -r results/t1303/blind "$out/blind"
diff -r results/t1303/review "$out/review"
cmp results/t1303/checks.csv "$out/checks.csv"
cmp "$out/blind/loci.csv" "$out/review/loci.csv"
```

Repeated runs of the blind count, the reviewed count and the checks
produced byte-identical CSVs. The convention ledger is a written audit.
