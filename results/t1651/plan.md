# T1651 plan: the vowel after ch and sh against real Latin pages

Issue #1254. A calibration of T1632, after Parisel (arXiv 2604.25979). Committed and pushed before
any Latin unit count, null, control or ratio is computed. "Choice" marks a step the issue leaves
open. The Voynich reference is T1632's GC2a ratio, **2.9457557155958316**, and is not recomputed.

## Change from the issue, agreed before any ratio

The issue lists "Dioscorides without the editor's footnotes (T1402's reading)" as a Latin text and
puts the only positive control on it. `dl/dioscorides/dioscorides.xml` is Wellmann's **Greek** text,
and its footnotes are the Latin apparatus. A letter count on the chapters, the one thing computed
before this plan:

| Reading | Greek words | Latin-letter words | `c`/`s` + vowel units |
|---|---:|---:|---:|
| Footnotes kept | 169,889 | 113,775 | 10,718 |
| Footnotes removed | 93,677 | 46 | 0 |

So the text cannot be scored or planted. The coordinator (t7r) agreed on 2026-12-23:

* Dioscorides is dropped.
* The one-arm positive control moves to **Pliny HN 20 to 27**.
* The Latin ratios are Pliny, the Vulgate and each CREMMA manuscript.
* Before the control runs, a forecast from Pliny's own permutation null must give the planted .10
  switch a pass rate of at least 95% of copies. If not, the run stops and reports.

The rest of the rule is unchanged.

## What has been seen

The table above, T1632's report and `power.json`, and character and markup inventories of the three
Latin sources (which letters, tags and ALTO zone labels occur, and which CREMMA files T641 hashed).
No `c`/`s` + vowel count of Pliny, the Vulgate or CREMMA.

## Data

| Text | Source | SHA-256 |
|---|---|---|
| Pliny | `dl/pliny/phi0978.phi001.perseus-lat2.xml` | `113b3df1fa7efe9fbb337fac01aec07cee474ca533386c1b6f3332fd34251c37` |
| Vulgate | `dl/bible/Latin.xml` | `5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31` |
| Page sizes | `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| CREMMA | `dl/t641_CREMMA-Medieval-LAT/src/data/*/*.xml` (commit `2925259`) | per file in `counts.json` |

`scripts/t1632_lib.py` (`f84de41f...`) supplies the chi-square, the permutation and the plant,
unchanged. The wrapper sets its `SEED` to 1651 and passes the number of categories.

## Units

* A unit is `c` or `s` followed at once by `a`, `e`, `i`, `o` or `u`, after folding.
* Choice, folding: casefold (so long s is `s`), NFD, drop every combining mark, then `v` to `u` and
  `j` to `i`. Abbreviation letters that NFD does not decompose stay as they are, so they are neither
  `c`, `s` nor a vowel. Nothing is matched across a space or a line break.
* Choice, Pliny: books 20 to 27. `note`, `bibl` and `head` elements are removed, as in T223 and
  T1266. `add` tags are removed **without** a space, because they sit inside words. T223 and T1266
  put a space there. Every other tag becomes a space.
* Choice, Vulgate: the text of every `<seg id="b.X.n.n">` in file order, as in T221.
* Choice, CREMMA: all 21 manuscript folders, not only the 7 that T641 hashed. The plain `.xml`
  files, not `.chocomufin.xml`. `MainZone` blocks and their `DefaultLine` lines only, so margin
  zones, headings, running titles and drop capitals are left out. One ALTO file is one page.

## Pages

* Sizes: GC2a's pages as T1632 scored them, from `t1632_lib.load` (185 eligible, less the 3 alone
  in their stratum): **182 pages, 11,569 units**. The sorted sizes of every stratum must equal the
  committed `results/t1632/power.json`.
* Choice: `power.json` sorts the sizes, so it has no page order. The pages are filled in manuscript
  order (first paragraph locus in the GC2a file).
* Pliny and the Vulgate are poured in text order: the first 11,569 units, each page taking the next
  n. A word's units may fall on two pages. A text with too few units is a bug and stops the run.
* CREMMA: a page is eligible with 20 or more units. A manuscript with one eligible page has no
  degrees of freedom and gives no ratio. No other minimum.

## Statistic

* `t1632_lib.score` with five categories in the order e, a, i, o, u. One stratum per poured text,
  one per CREMMA manuscript, each manuscript scored alone. Ratio = chi-square over df.
* Null: 10,000 permutations of a text's units between its own pages, seed 1651. The 99th percentile
  is element 9,900 (from 0) of the sorted ratios.

## Positive control, scored first, on Pliny

* A copy: `t1632_lib.planted` on the poured pages. Each page takes one of two mixes by a fair coin,
  with e shares .05 below and above the text's pooled share, and redraws all its units from it.
* Choice: "that text's own 99th permutation percentile" is the 99th percentile of the poured
  Pliny's permutation null, one value for all copies.
* 20 copies, seeds `1651-pliny-pos-<0..19>`. A copy passes if its ratio is above that percentile.
  **Bar: at least 18 of 20.**
* No negative control: the issue's rule has one arm.

### Forecast, before the control

2,000 further copies, seeds `1651-pliny-forecast-<i>`, against the same percentile. **If fewer than
95% pass, the run stops and reports to the coordinator**: no control, no ratio, no verdict. The
forecast uses only Pliny's page sizes and pooled mix. Neither it nor the control computes the
ratio of the poured Pliny itself.

## Decision, in this order

1. **control-failed**: fewer than 18 of 20 copies pass. No Latin ratio is computed.
2. **undecided**: no CREMMA manuscript gives a ratio.
3. **supported**: 2.946 is above every Latin ratio.
4. **refuted**: 2.946 is at or below the median of the Latin ratios.
5. **mixed**: otherwise.

The Latin ratios are Pliny, the Vulgate and one per CREMMA manuscript. A manuscript with few pages
has a noisy ratio and still counts. Each ratio is reported with its own null, so this can be seen.

## Reported, not deciding

* Each text's ratio, df, null 99th percentile and permutation p.
* The same ratio with two categories, `a` against the other four vowels. Choice: this is how "the
  ratio for a in place of the vowel set" is read.
* CREMMA's manuscripts pooled as strata of one text, the other reading of "one stratum per text".
* CREMMA with a superscript letter (Unicode `COMBINING LATIN SMALL LETTER ...`) breaking the pair
  instead of being dropped, since `c` + superscript `a` + `x` otherwise reads as `cx`.

## What the comparison cannot tell apart

Poured text keeps its own word order but not its own page breaks, and its pages take Voynich sizes.
CREMMA keeps real pages but its sizes, hands, abbreviation and genre differ from the Voynich's.
The Latin vowel set has five members and the Voynich's four.

## Order, commands and reproducibility

Python 3.14, standard library, `nice -n 10`, one process.

```
python3.14 -B -s scripts/t1651_lib.py                                  # self-test
python3.14 -B -s scripts/t1651_run.py counts   <dl> results/t1651      # commit before any ratio
python3.14 -B -s scripts/t1651_run.py forecast <dl> results/t1651      # commit
python3.14 -B -s scripts/t1651_run.py control  <dl> results/t1651      # commit
python3.14 -B -s scripts/t1651_run.py score    <dl> results/t1651
sh scripts/t1651_repeat.sh <dl> results/t1651 <scratch>                # hash seed 1, cmp
```

Stages run with `PYTHONHASHSEED=0` and again with 1. No value depends on set order.
