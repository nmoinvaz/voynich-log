# T1061 · Whole-page recount of doubtful spaces

**Supported.** All [registered checks](checks.csv) reproduce. T746 remains
exploratory. The excess of doubtful spaces is larger on long final lines
than on long middle lines in both readings. The original rule calls this
final-specific. Middle lines also exceed the whole-page expectation.
[T750](../t750/README.md) lacked power under the same-length exchange,
so these results leave the role of line length unresolved.

| Reading | Final marks | Middle marks | Final ratio | Middle ratio | Difference | Paired 95% interval |
|---|---:|---:|---:|---:|---:|---|
| ZL3b | 90 | 1,438 | 1.447 | 1.078 | +.369 | [.070, .669] |
| GC2a | 133 | 1,190 | 1.434 | 1.107 | +.327 | [.095, .593] |

A ratio divides the group's marks by the sum of its expected marks
under exchange within each page. The intervals are percentile intervals
over 2,000 bootstrap samples of whole pages. Each draw uses the same
pages and multiplicities for both ratios. No draw was undefined.
[Estimates and individual intervals](estimates.csv)

## Control results

| Reading | Raised hits | Plain hits | Required raised hits |
|---|---:|---:|---:|
| ZL3b | 16/20 | 0/20 | 16 |
| GC2a | 17/20 | 0/20 | 16 |

ZL passes exactly at the threshold. Each plant raises the rate of
doubtful spaces on long final lines by a factor of 1.3 and updates the
page expectations. The call requires a positive lower endpoint for
the paired difference. [Controls](controls.csv) · [Copies](trials.csv)

## Unstated steps

I counted five delegated conventions in the original plan.

| Step | Convention used |
|---|---|
| Line keys | Match numeric P loci on numbered folio faces with an optional panel digit to the ZL inventory. Exclude fRos. Determine each reading's paragraph roles before filtering lines. |
| Breaks | A page change, @, an explicit start or the preceding paragraph end opens a paragraph. |
| Word slots | Count unreadable pieces toward the median. Keep first alternatives and brace contents. Strip comments and hand tags. Drawing breaks override adjacent periods and commas. |
| Readability | Use T442's pooled GC table. Require lowercase a–z throughout each comma-linked group and leave out gaps bordering an unreadable group. |
| Order | Sort page identifiers lexically. Place final slots before middle slots when sampling. Draw raised then plain copies on one stream per reading. Restart the page sampler at 746 per copy. |

## Independence and replay

I wrote T727 and T735 and inspected the loader chain for T1053. This
recount reuses my T1053 parser with paragraph roles retained. The paired
resampler and controls are new. I checked delegated choices in T746
without importing or executing the reviewed code. Inputs include the
[T442 table](../t442/t442b_tables.json). Only the primary pooled comparison
and registered controls enter this review.

[Plan](plan.md) and [toy checks](toy.csv) were frozen at `baaf893a`.
On two toy pages every paired sample gives a difference of one. Swapping
middle-page identities broke that check. Commit `8659f63f` froze both
passing gates before either observed comparison. All generated CSVs
matched byte for byte.

From the worktree root with `DATA` set to the directory containing `ivtff/`

```sh
nice -n 10 python3 -I -B scripts/t1061_recount.py toy
nice -n 10 python3 -I -B scripts/t1061_recount.py controls
nice -n 10 python3 -I -B scripts/t1061_recount.py score
nice -n 10 python3 -I -B scripts/t1061_recount.py --verify
```

The deliberate pairing error must exit with status 1.

```sh
nice -n 10 python3 -I -B scripts/t1061_recount.py --mutate
```
