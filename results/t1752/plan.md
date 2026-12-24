# T1752 plan: do scribes' consecutive pages lean alike, with all manuscripts' page pairs pooled?

Issue #1358. A new test, not a recount. It is T1747 (#1353) with the page pairs of all manuscripts
pooled into one statistic. T1747 was undecided because only 2 manuscripts had the pages to decide alone.
Only real manuscripts are counted. Nothing is decoded.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1747's counts: pages, scored pages, pairs and `V` per manuscript. No `z` in page order, no product.
* T1736's score: each manuscript's mean `z^2`, unordered. H1 87.24, H5 11.51, H13 7.71, H11 4.89,
  H12 2.42, H4 1.47. With scribe and work held: H1 2.93, H5 4.32, H13 6.13.
* T1701's `r` and `D` on the Voynich.
* No correlation or product over page order on any manuscript.

## A weakness of the statistic, stated before any value

The mean product of `z` weighs a manuscript by the size of its `z`, not only by its pairs. H1's mean
`z^2` is about 30 times the typical manuscript's, so H1 is likely to weigh more than all the others
together. Most of H1's spread lies between scribes or works (87.24 falls to 2.93 with both held). Pages
of one block are consecutive and lean alike, while the null shuffles across blocks. So a low `p` could
come from one manuscript's changes of scribe or work, not from a habit carried over the page turn.

The issue's statistic and bars decide as written. The readings without H1 and with scribe and work held
are reported beside the verdict to show how much rests on this.

## Data

As T1747: the files of `results/t1616/SHA256SUMS` under `~/Source/voynich-log/dl`, checked by the loader
on every run that reads the corpus. No IVTFF file is read, though the assignment message names them: the
corpus is T1736's medieval manuscripts, and the Voynich's values are quoted from T1701's report.

`scripts/t1752_pool.py` imports T1747's script and stops unless these hashes hold:

| Reused file | SHA-256 |
|---|---|
| `scripts/t1747.py` | `c38e2afb511b83a2dc3117829046edd6c236309dd3ed0f5f9ba1db70a979b417` |
| `scripts/t1736.py` | `97ddb34f81e86467721cecfb4c360e4da6270a9b1059ac0482d8f473d968729a` |
| `scripts/t1731.py` | `e6b1fa1a1eaea51a0362cb6f468acc0057e604096e94abc4edd33008565eb3b6` |
| `scripts/t1731_load.py` | `178b61cefb55d442f6027544ca33be233254cff4f5a1029e66dc08b029847373` |
| `scripts/t1663.py` | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |
| `scripts/t1616_load.py` | `af3251f0f4754e93714f0b47597dd0eba4ddc36b23d5ddb4bd7e5ddfadcc58db` |
| `scripts/t1616_marks.py` | `2e748b5486cefc0c1bed993af49afb431e1ab11ca524325e18234e080f425fb1` |
| `results/t1747/counts.json` | `2547bf7e33c619216b22fd25529d11098e32ee9e0ec5c35d51857007af5e4652` |
| `results/t1747/order.json` | `1feeef1d8d178915128470918a24b07ea701344db1a377a0b2dd0a1115b247a3` |
| `results/t1736/forecast.json` | `7110c210fea2ee0a1dc609346d574dbd83391e7f7231b617f52f5166e34ae85e` |

Every step that reads the corpus stops unless each manuscript's counts equal T1747's.

## Units

As T1747: T1736's page cell (all twins pooled, strata by twin), `z = (O - E) / sqrt(V)`, a page scored
with at least 5 twin tokens, and T1747's page order and consecutive pairs.

## Admitted manuscripts

A manuscript enters if it passed T1736's forecast or has at least 10 scored pages, and its page order can
be read. **Choice**: "T1736 admitted" means passed its forecast. All six that did also have 10 pages, so
the choice only bears on H8, which has page cells in T1736, 2 scored pages here and 1 pair. It is out.

| ID | Language | Twins | Pages | Scored | Pairs | Median `V` | Passed T1736 |
|---|---|---:|---:|---:|---:|---:|---|
| D1 | German | 3 | 21 | 21 | 20 | 0.66 | no |
| D4 | German | 3 | 26 | 15 | 9 | 0.85 | no |
| H1 | Middle Dutch | 147 | 121 | 121 | 119 | 26.82 | yes |
| H3 | Middle Dutch | 15 | 122 | 113 | 104 | 0.93 | no |
| H4 | Middle Dutch | 22 | 117 | 117 | 116 | 2.55 | yes |
| H5 | Middle Dutch | 50 | 82 | 82 | 81 | 7.65 | yes |
| H7 | Middle Dutch | 7 | 451 | 426 | 404 | 0.09 | no |
| H9 | Middle Dutch | 11 | 88 | 84 | 80 | 1.05 | no |
| H11 | Middle Dutch | 32 | 159 | 107 | 104 | 5.09 | yes |
| H12 | Middle Dutch | 105 | 444 | 443 | 441 | 2.66 | yes |
| H13 | Middle Dutch | 75 | 184 | 184 | 183 | 6.17 | yes |

1,661 pairs in all.

## Statistic and null

* Statistic: the mean of (earlier page's `z` x later page's `z`) over all consecutive scored pairs of all
  admitted manuscripts, each pair counted once. No centering.
* Null: 10,000 orders, one `random.Random(1752)` for the run. In each order every manuscript's pages,
  scored or not, move among that manuscript's folio places, and pairs are rebuilt, as T1747. No page
  leaves its manuscript.
* One-sided `p = (1 + orders at or above the observed) / 10,001`, slack 1e-9.

## Gates, in order

1. **Size check**, 1,000 copies each, at most 20 with `p` below .01.
   * **Page leans** (seed 17523): each page draws a lean from a normal with SD .6 log-odds, on its own.
     Labels are redealt within each twin with its total kept (T1736's plant), and `z` is computed as for
     the real pages. This keeps the pages' real sizes.
   * **Independent `z`** (seed 17524): `z` is standard normal on every page.
   * **Choice**: the issue's "page leans independent across pages" can mean either. Both must pass.
2. **Power forecast**, from counts alone (seed 17521): 1,000 copies with `z` itself an AR(1) series,
   lag-one correlation .3, along all pages of each manuscript. At least 970 must have `p` below .01. If
   fewer, the correlation that would give 97% is found by bisection and reported.
3. **Positive control** (seed 17522): 20 more such copies. At least 18 must have `p` below .01.

A gate that misses: **control-failed**, and the manuscripts are not scored. There is no separate negative
control: the size check is it.

## Decision

| `p` | Verdict |
|---|---|
| below .01 | supported: carry-over is ordinary |
| above .05 | refuted |
| .01 to .05 | mixed |

A hash mismatch, a bug, or a difference between two runs stops the task. No bar changes after a value is
seen.

## Reported, not deciding

Each with its own orders, `random.Random(1752)`, and with Pearson's `r` over the same pairs.

* Each manuscript alone, its share of the pooled sum of products, and the pool without it.
* Herne manuscripts only: all pages, scribe and work held in the strata, and the same without H1. D1 and
  D4 record neither scribe nor work, so they are left out of these.
* Herne hand-made (ground-truth) pages only and machine-read (HTR) pages only.
* T1736's floor (`V` of at least 2) in place of 5 tokens.
* **Planted power through labels** (seed 17525): 200 copies where the page leans of the size check form
  an AR(1) series with lag-one correlation .3 along each manuscript. The issue's forecast plants `z`
  itself, which costs thin pages nothing. This says what a lean carried over the page turn would give.
* The Voynich beside it: T1701's `IT2a` pooled consecutive `r` .459, far-pair `r` .139, `D` .320. Not the
  same quantity: T1701 pools five classes and holds quire and Currier language.

## What the statistic cannot tell apart

* A habit that runs over the page turn from a change of scribe, work or exemplar in mid-manuscript.
* A scribe's lean from a transcription's: most Herne pages are machine readings, and one model or one run
  of faint pages covers neighbors.
* The Herne expansions are not hand-checked. Latin scribes are not tested.

## Commands and reproducibility

Python 3.14, standard library, `nice -n 10`, at most 2 processes. No value depends on set order.

```
python3.14 -B -s scripts/t1752_pool.py check
PYTHONHASHSEED=0 sh scripts/t1752_run.sh list <dl> results/t1752 <scratch>
PYTHONHASHSEED=0 sh scripts/t1752_run.sh size <dl> results/t1752 <scratch>
PYTHONHASHSEED=0 sh scripts/t1752_run.sh forecast <dl> results/t1752 <scratch>
PYTHONHASHSEED=0 sh scripts/t1752_run.sh control <dl> results/t1752 <scratch>
PYTHONHASHSEED=0 sh scripts/t1752_run.sh score <dl> results/t1752 <scratch>
PYTHONHASHSEED=0 sh scripts/t1752_run.sh power <dl> results/t1752 <scratch>
```

Size and forecast are committed before the control, the control before the score. The steps are then made
again under `PYTHONHASHSEED=1` into `<scratch>` and compared with `cmp`.
