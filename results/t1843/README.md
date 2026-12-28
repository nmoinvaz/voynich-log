# T1843: a scribe who picks spellings by matching the page

Issue #1451. Plan: [plan.md](plan.md), amended before any fit in [plan_amendment.md](plan_amendment.md).

**Mixed under the plan's rule. In substance the habit does not help.** On held-out seeds 735 to 739 the page scribe
(g = .25) has 13 of 26 traits in band against the combined scribe's 14 in Currier B, and 14 against 14 in A. Of the
eight traits both earlier scribes miss, it brings one into band, opening d>q in A, and none in B. It loses word-pair MI
in both sections. The rule calls this mixed because A gains one of the eight. Nothing here reads or decodes the
manuscript.

## Deciding values

| Check | Bar | Value | Result |
|---|---|---|---|
| B: traits in band of 26, page against combined | more | 13 against 14 | fails |
| B: of the eight | more | 0 against 0 | fails |
| A: traits in band of 26 | more | 14 against 14 | fails |
| A: of the eight | more | 1 against 0 | holds |
| Page scribe, lowest share read back | at least 99% | 99.02% (A), 99.09% (B) | met |
| Controls 1 to 5 ([controls.md](controls.md)) | all pass | all pass at g = .5 | met |
| Repeat, B seed 735, PYTHONHASHSEED 0 and 1 | identical, equal to held out | both | met |

Every trait with the manuscript's value and both scribes' medians and ranges is in [t1843.md](t1843.md). The fit is in
[fit.md](fit.md): on B seeds 730 to 732, g = .25 had 16 of 26 in band and 2 of the eight, g = .5 had 14 and 1.

## What the habit did

| Trait (manuscript B / A) | Combined, B / A | Page scribe, B / A |
|---|---|---|
| Echo peak (+.059 / +.031) | -.007 / -.005 | +.105 / +.125 |
| Same-opening O/E (.77 / .48) | .94 / .95 | .89 / .92 |
| Opening MI z in paragraphs (11.6 / 15.3) | 6.6 / 5.6 | 6.6 / 4.7 |
| Opening q>ch O/E (3.45 / 2.62) | 1.12 / 1.31 | 1.20 / .96 |
| Opening d>q O/E (1.74 / 1.43) | .87 / .83 | .91 / **1.30** |
| Word-pair MI excess (+.082 / +.060) | **+.075** / **+.053** | +.061 / +.044 |

Medians of 5 seeds; bold is in band.

* **Matching the word above is too strong.** At a quarter of words it takes the echo peak from zero to nearly twice
  the manuscript's in B and four times in A. The manuscript's vertical echo is a weak pull, not copying.
* **The opening rule barely moves the openings.** The same body under a different first glyph cuts same-opening O/E a
  little (.94 to .89 in B) but leaves the opening tie (MI z) where it was and does not make q>ch. It acts on only a
  quarter of openings, and stronger glancing fails the reader bar (below).
* **Matching the last word loosens word pairs.** Re-picking a spelling to look like its neighbor breaks the chart's
  pairing, so word-pair MI falls out of band in both sections.

Split share, the whole-word share of the link and same word twice did not move.

## Limits

* The reader bar caps the habit. Readback falls as g rises (99.07% at 0, 98.86% at 1 on B seed 700), because T504's
  reader expects the chart and card odds. Only g of .5 or less could be tested, so a scribe who matches the page on
  most words is untested here.
* The eight traits were the habit's target, and the fit used section B, so A is the cleaner test. A gains one trait.

## Commands

| Command (from the repo root; `<work>` a folder outside the repository) | Exit |
|---|---:|
| `sh scripts/t1843_run.sh <work> results/t1843 control`, first version | 1 (control 5 failed at g = 1) |
| `sh scripts/t1843_run.sh <work> results/t1843 reads` | 0 |
| `sh scripts/t1843_run.sh <work> results/t1843 control`, amended | 0 |
| `sh scripts/t1843_run.sh <work> results/t1843 fit` | 0 |
| `sh scripts/t1843_run.sh <work> results/t1843 run` | 0 |
| `sh scripts/t1843_run.sh <work> results/t1843 sets` | 0 |

## What went wrong

* **Control 5 failed as first written.** At g = 1 the text read back at 98.86%. The amendment dropped .75 and 1 from
  the grid before any fit, with the bar unchanged ([plan_amendment.md](plan_amendment.md)).
* **The first held-out run was cut off** when this machine shut down, before any text finished. The rerun used texts
  the cut-off run had already generated in the work folder. The repeat stage regenerated B seed 735 for both scribes
  from empty work folders under two hash seeds, and both equal the held-out runs.
