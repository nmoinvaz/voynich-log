# T1747 plan: do medieval scribes carry their abbreviation lean across the page turn?

Issue #1353. A new test, not a recount. T1701 found that consecutive Voynich pages lean alike (`D`
.320). Here the lean is a page's share of abbreviated forms (T1736), and the question is whether one
page's `z` predicts the next page's. Only real manuscripts are counted. Nothing is decoded.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1736's report and counts: each manuscript's mean `z^2` and page by page `V`. T1701's `r` and `D`.
* For this plan, the folio labels of the Herne pages and their row order. Every label parses and no row
  goes back a folio.
* No page's `z`, and no correlation over page order.
* The page totals are known, so power can be guessed: by Fisher's approximation a manuscript needs about
  190 consecutive pairs to reach 97% at `r` = .3. Few manuscripts have that many pages. The issue's
  bars are kept as they are.

## Data

As T1736: the files of `results/t1616/SHA256SUMS` under `~/Source/voynich-log/dl`, checked by the loader
on every run. No IVTFF file is read, though the assignment message names them: the corpus is T1736's
medieval manuscripts, and the Voynich's values are quoted from T1701's report.

| Reused file | SHA-256 |
|---|---|
| `scripts/t1736.py` | `97ddb34f81e86467721cecfb4c360e4da6270a9b1059ac0482d8f473d968729a` |
| `scripts/t1731.py` | `e6b1fa1a1eaea51a0362cb6f468acc0057e604096e94abc4edd33008565eb3b6` |
| `scripts/t1731_load.py` | `178b61cefb55d442f6027544ca33be233254cff4f5a1029e66dc08b029847373` |
| `scripts/t1663.py` | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1616_load.py` | `af3251f0f4754e93714f0b47597dd0eba4ddc36b23d5ddb4bd7e5ddfadcc58db` |
| `scripts/t1616_marks.py` | `2e748b5486cefc0c1bed993af49afb431e1ab11ca524325e18234e080f425fb1` |
| `results/t1736/counts.json` | `684fc12b0461e298e5fd544de4f6b5b328fd4f339390a3089a6cecba5b85979d` |

## Units

`scripts/t1747.py` imports T1736's script and uses its cell.

* Manuscripts, lines, words, expansions, twins (at least 5 mid-line tokens of each form) and tokens:
  unchanged. The counts step stops unless every twin list equals T1731's.
* Page cell: one page, all its twins pooled, strata by twin. `z = (O - E) / sqrt(V)`, `O` the page's
  abbreviated twin tokens.
* A page is **scored** with at least 5 twin tokens. **Choice**: this floor, from the issue, replaces
  T1736's `V` of at least 2. A token counts if its twin has both forms in the stratum, which twins
  always do here. The counts step stops unless every T1736 cell of 5 tokens or more has T1736's token
  count and `V`.

## Page order

| Source | Order read from |
|---|---|
| Herne | the `folium` column of `manuscript_data_metadata.xlsx`, one page per image; rows are in folio order |
| Berlin | the order of `surface` elements in the TEI file |
| CREMMA | not read: no twins, so no scored page |

* A label `Nr` is page side `2N`, `Nv` is `2N+1`. An opening such as `14v-15r` covers both sides.
* **Choice**: page B is **consecutive** to page A when B's first side is A's last side plus 1. A gap in
  the folios is not a page turn. Openings (H8, H10, H11) are one page cell each, as in T1736, and the
  turn is between openings.
* A Berlin surface's side is its place in the file.
* A manuscript with a Herne label that does not parse is left out and counted.
* A pair needs both pages scored. An unscored page is not skipped over.

## Statistic and null

* `r` = Pearson correlation of (earlier page's `z`, later page's `z`) over a manuscript's consecutive
  scored pairs.
* **Null**: 10,000 orders of all the manuscript's pages, `random.Random(1747)` per manuscript. The
  folio places stay, the pages move among them, and pairs are rebuilt, as T1701's main null.
* One-sided `p = (1 + orders with r at or above the observed) / 10,001`, slack 1e-9. An order with
  fewer than 3 pairs or no spread counts as at or above.

## Power forecast, controls

* **Forecast**, from `counts.json` alone, no corpus read: 1,000 copies, `random.Random(17471)`. Each
  draws `z` along all the pages in order: the first from a standard normal, then `.3 x previous +
  sqrt(.91) x noise`. **Choice**: the AR(1) series is `z` itself, as the issue words it, with no label
  redeal. A copy counts if its `p` is below .01 under the orders above.
* A manuscript **qualifies** if at least 970 of 1,000 count (**choice**: 1,000 copies). One with fewer
  than 3 pairs counts none. Fewer than 4 qualifying: **undecided**, and no `r` is computed.
* **Positive control**, on the first qualifying manuscript in T1616's order: 20 such copies,
  `random.Random(17472)`. At least 18 must have `p` below .01.
* **Negative control**, same manuscript: 20 copies with independent `z`, `random.Random(17473)`. At most
  1 may have `p` below .01. By chance alone two or more do so 1.7% of the time.
* Either control missing its bar: **control-failed**, and no manuscript is scored.
* `check` runs the path from labels to `z` to pairs to `r` on made-up data.

## Decision

`p` below .01 is a pass. Share of qualifying manuscripts that pass.

| Result | Verdict |
|---|---|
| fewer than 4 qualify | undecided |
| a control misses | control-failed |
| at least half pass | supported |
| none passes | refuted |
| otherwise | mixed |

A hash mismatch, a bug, or a difference between two runs stops the task. No bar changes after a value
is seen.

## Reported, not deciding

* Manuscripts left out, by reason.
* For each qualifying manuscript, `r` and its `p` with strata split by scribe and work.
* The same on ground-truth pages only and on machine-read pages only, each with its own strata.
* T1736's floor (`V` of at least 2) in place of 5 tokens.
* Each `r` beside the Voynich's: T1701's `IT2a` pooled consecutive `r` .459, far-pair `r` .139, `D` .320.
  They are not the same quantity: T1701 pools five classes and holds quire and Currier language.

## What the statistic cannot tell apart

* A habit that runs over the page turn from a change of scribe, work or exemplar in mid-manuscript: a
  block of like pages raises `r`, and the deciding null shuffles across blocks. The scribe and work
  reading speaks to the first two only.
* A scribe's lean from a transcription's: most Herne pages are machine readings, and one model or one
  run of faint pages covers neighbors.
* The Herne expansions are not hand-checked. Latin and, in practice, German scribes are not tested.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes. No value depends on set order.

```
python3.14 -B -s scripts/t1747.py check
PYTHONHASHSEED=0 sh scripts/t1747_run.sh counts <dl> results/t1747 <scratch>
PYTHONHASHSEED=0 sh scripts/t1747_run.sh forecast <dl> results/t1747 <scratch>
PYTHONHASHSEED=0 sh scripts/t1747_run.sh control <dl> results/t1747 <scratch>
PYTHONHASHSEED=0 sh scripts/t1747_run.sh score <dl> results/t1747 <scratch>
```

Counts and forecast are committed before any `r`, the controls before the score. The steps run are then
made again under `PYTHONHASHSEED=1` into `<scratch>` and compared with `cmp`.
