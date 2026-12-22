# T895: with word frequency held, are neighboring words still alike?

Issue #498, plan `plan.md` (hash in `plan.sha256`), script `scripts/t895_run.py`.

## Verdicts

| arm | verdict | excess ZL3b | excess IT2a | bar | one-sided p |
|---|---|---|---|---|---|
| length (correlation) | supported | +.089 | +.088 | .02 | .0001 / .0001 |
| gallows | supported | +18.7% | +18.8% | 5% | .0001 / .0001 |
| first glyph | undecided | +2.8% | +3.2% | 5% | .025 / .010 |
| last glyph | refuted | +2.4% | +2.2% | 5% | .002 / .004 |

"Refuted" means below the bar. The last glyph still shows a small likeness.

The gate passed in all 8 arm and reading cells (`gate.csv`): plants called 193 to 200 of 200, shuffled copies called 0, refuted band reached 193 to 200.

## Is it the neighbor, or the line? (added after scoring, no verdict)

The null shuffles across a whole page, so lines that differ from each other also show up as likeness. `scripts/t895_lags.py` measures words 1 to 5 places apart in a line under the same null (`lags.csv`). Values are ZL3b / IT2a.

| arm | 1 apart | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| length | +.089 / +.088 | +.015 / +.008 | +.005 / +.005 | -.004 / -.010 | +.006 / +.000 |
| gallows | +19% / +19% | +19% / +19% | +11% / +12% | +10% / +9% | +6% / +7% |
| first glyph | +3% / +3% | +10% / +10% | +9% / +10% | +6% / +5% | +1% / +2% |
| last glyph | +2% / +2% | +5% / +5% | +2% / +2% | +2% / +1% | +1% / +2% |

- Length likeness belongs to adjacent words. It is nearly gone two words apart.
- Gallows likeness does not. Words two apart share a kind as often as adjacent ones, so its "supported" is about nearby words, not neighbors.
- Adjacent words share a first glyph less often than words two or three apart.

## Beside, no verdict

Excess, ZL3b / IT2a (`beside.csv`).

| variant | length | first | last | gallows |
|---|---|---|---|---|
| as scored | +.089 / +.088 | +3% / +3% | +2% / +2% | +19% / +19% |
| frequency not held | +.102 / +.100 | +3% / +3% | +3% / +2% | +19% / +19% |
| exact count held | +.057 / +.060 | +4% / +5% | +3% / +3% | +15% / +15% |
| near pairs kept | +.101 / +.097 | +5% / +5% | +3% / +3% | +21% / +21% |
| A alone | +.056 / +.055 | +4% / +4% | +7% / +6% | +17% / +17% |
| B alone | +.108 / +.109 | +2% / +3% | +1% / +1% | +19% / +19% |
| doubtful spaces joined | +.067 / +.088 | +3% / +3% | +2% / +2% | +19% / +19% |

- With exact count held, 21% of words are alone in their stratum and cannot move. The lower length value mixes that with any frequency the band let through.
- "Doubtful spaces joined" comes from `lags.csv`. IT2a has almost none, so it barely changes.
- Gallows kinds apart: p/f +258% / +265%, t +30% / +27%, k +6% / +6%. p and f crowd paragraph first lines, which a page-wide shuffle does not hold. That cause was not tested here.

| control | length | first | last | gallows |
|---|---|---|---|---|
| 190 Bible stretches, median | -.041 | -9% | +17% | |
| Bible range | -.166 to +.075 | -34% to +16% | -23% to +75% | |
| 20 Timm texts, range | -.030 to +.000 | +7% to +16% | +11% to +20% | +29% to +46% |
| Naibbe | -.031 | -1% | -0% | -1% |

- The scored length value is above all 190 Bible stretches. The ZL3b value with doubtful spaces joined is not.
- Neither Timm nor Naibbe has the length likeness.
- Bible stretches use letters and 2,000 draws.
- The plan says three Timm texts. All 20 from T795 ran.

## Limits

- Frequency is held to within a factor of two.
- The result does not say why adjacent words match in length.
- The lag table was not registered and has no gate of its own.

## Run

macOS, Python 3.14 with numpy, one process at nice -n 10. Gate under 1 min, score under 1 min, beside about 12 min, lags under 3 min.

    t895_run.py REPO DL results/t895 {reader,gate,score,beside}
    t895_lags.py REPO results/t895

REPO holds `voynich_20261028/`, DL holds `bible-corpus/`.
