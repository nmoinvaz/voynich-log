# T1735 plan: does a page's stroke lean grow with how hard the page is to read?

Issue #1341. A new test, not a recount. T1712 and T1732 found that the run-length twins of a page lean
the same way. If that came from faint or crowded ink that every transcriber reads the same wrong way,
pages that are hard to read should lean more. No decoding: word forms and marks are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* The issue. The runner also ran earlier lean tasks, and T1679's page z (by class) are committed. They
  have never been set against legibility by me.
* Totals of the marks in `ZL3b-n.txt` (lines holding an alternative reading or `?`), and samples of
  them, to define the share. No count per page.
* `scripts/t1735.py` has run only its self-test, on made-up data.

## Inputs

| File | Role |
|---|---|
| `dl/ivtff/ZL3b-n.txt` | legibility share |
| `dl/ivtff/IT2a-n.txt` | page lean, decides |
| `dl/ivtff/GC2a-n.txt` | page lean, not deciding |
| `results/t1679/t1639_pairs.md` | twin lists |
| `results/t1679/score_IT2a.json` | committed page z, reproduced as a check at score time |
| `scripts/t1712.py`, `t1696.py`, `t1679.py`, `t1663.py` | strata, tokens, cells, plants |

The scripts stop on a SHA-256 other than the one they or the imported scripts name.

## Legibility share

* Words of every ZL3b paragraph locus (type `P`, any locator), split at `.`, `,`, `<->` and `<~>`.
* A word is uncertain if it holds an alternative reading `[a:b]` or an illegible glyph `?`.
* Choice: an uncertain space (`,`), a ligature brace, a high-ascii code, the plume apostrophe and a
  transcriber's comment are not doubt about a glyph, and do not count.
* Share: uncertain words / words. Pages are matched to `IT2a` by folio name. A page with no ZL3b
  paragraph word is left out and listed.

## Page lean

* T1712's tokens and strata: mid-line words of the 12 `e` and 8 `i` run-length twins, a stratum being
  Currier language x class x twin x fifth of the line.
* Choice: the page z is `(O - E) / sqrt(V)`, pooled over all the page's twin tokens of both classes,
  with `O` the longer forms. Each token counts once. T1712's floor of `V >= 1` on a single twin's cell
  is not applied, as it would drop most tokens of small cells.
* Pages with at least 10 twin tokens. Lean: `|z|`.

## Statistic and null

* Spearman rho of lean and share over the pages, tied ranks averaged.
* 10,000 permutations of the share among pages of one Currier language (`$L`; pages without one form a
  group), `random.Random(1735)`. One-sided upper: p = (1 + permutations at or above) / 10,001. Ranks
  are doubled to whole numbers, so ties are exact. The same permutations serve every manuscript.

## Made-up manuscripts

T1696's `planted`: within each stratum the labels are redealt with each token's odds of the longer form
multiplied by `exp(lean)`, keeping the stratum's margins.

* Choice: one lean per page, normal with mean 0, shared by all its twins of both classes.
* Independent of legibility: SD .6 on every page (choice: T1712's SD).
* Growing: SD linear in the share, .3 at the lowest share among scored pages and .9 at the highest.
  A page not scored takes the SD of its share, held within those ends.

## Gates, in order

Each is committed before the next runs.

1. **Counts**: the share and token counts per page. No z of the manuscript.
2. **Calibration**: 20 independent copies, `random.Random(17351)`. At most 1 may give p below .01.
3. **Forecast**: 1,000 growing copies, `random.Random(17352)`. At least 970 must give p below .01. If
   not, the growth that would: SD .3 at the lowest share and the smallest top SD on the grid 1.0 to
   3.0 by .1, then 3.5, 4, 5, 6, 8, that reaches 970.
4. **Positive control**: 20 growing copies, `random.Random(17353)`. At least 18 must give p below .01.

A missed gate is **control-failed**: nothing further runs and the manuscript is not scored.

## Decision, from `IT2a` pooled over `e` and `i`

1. **control-failed**: a gate missed.
2. **supported** (the lean grows on hard-to-read pages, a reading effect): p < .01.
3. **refuted** (it does not track legibility): p > .05.
4. **mixed**: otherwise.

**undecided** (abstain): under 20 scored pages, or every share alike. A bug, a hash mismatch or a
difference between two runs stops the task. No bar changes after a value is seen.

## Reported, not deciding

* With the forecast: power of growing copies with a separate lean per page and class
  (`random.Random(17355)`), the other reading of "page lean".
* After the score: `IT2a` `e` and `i` apart, `GC2a` pooled, `e` and `i`, each with its own pages of at
  least 10 tokens. The other reading of the page z: only T1712's qualifying twin cells. Rank
  correlations of twin tokens per page with lean and with share.
* Size: 1,000 independent copies (`random.Random(17354)`), run if the calibration passes.

## Commands and reproducibility

Python 3.14.10, standard library, one process at `nice -n 10`.

```
python3.14 -B -s scripts/t1735.py check
bash scripts/t1735_phase.sh PHASE <dl>        # counts, calibration, forecast, size, control, score
bash scripts/t1735_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`. The repeat remakes every output into `<scratch>` under seeds 1
to 4 and compares each with `cmp`.
