# T508 plan: repeat screen with a weak habit and a frequency spectrum

Issue #124. Fixed before any plant or calibration ran. Builds on T488 (F571), whose script `t488_repeat_bands.py` is imported unchanged (its bands, its type-count rule and its respelling). The script is `scripts/t508_screen.py`.

## Question

T488's plant had band ratios of 4-5. The Voynich's are 1.24-1.47. With a plant in the Voynich's range, does the spectrum of which word types repeat (not how often) let the screen keep the true scheme and drop the wrong ones?

## Statistics

A short-range repeat is a word whose type occurs in the 10 words before it on the same 300-word page (T488's page, T001's shuffle unit). Never across a page.

- Bands: T488's three, lag 1, lags 2-4 and lags 5-10, as ratios over the within-page shuffle.
- Spectrum: rank the text's word types by frequency (ties by first appearance) and cut them into ten deciles. A decile's statistic is its share of all short-range repeats over its share under a within-page shuffle. The shuffle's expectation is exact (no sampling): a type seen c times on a page of n words has expected repeats c/n x sum over positions j of (1 - C(n-c, m_j) / C(n-1, m_j)), with m_j = min(10, j).
- Two cuts of the deciles are computed for every text:
  - `type`: ten equal groups of word types. This is the issue's definition and it decides.
  - `mass`: ten groups of equal token mass, a type going to the decile where its first token falls. Exploratory.
- A decile is tested only when its shuffle expectation is at least 5 repeats in both texts compared. Otherwise it is skipped, not counted as a pass. Reason: on the Voynich 97-99% of repeats fall in the first type decile (A: 666 expected repeats in decile 1, 6 in decile 2, 1 or fewer in the rest), so the type cut has only two testable deciles. Seen on the Voynich before any plant or calibration ran; nothing else was looked at.
- Three statistic sets are scored per pair: `bands` (the three bands, T488's screen), `type` (bands + tested type deciles) and `mass` (bands + tested mass deciles).
- Deviation: |log(model / Voynich)| per tested statistic, ratios floored at .01 as in T488. A pair survives at tolerance tol when every deviation is at most tol and its type count passes the type-count rule (within 25% of both Voynich A and B).

## Plant

The scribe is T471's: k signs per unit, the last sign reused with probability p if the unit came within W words. The planted unit is the 2-letter chunk ("chunk 2"), from the same stretch of each language as T488's (units after Bible word 60,000).

Languages: Latin, Arabic, Tagalog. Plant grid: k in {2, 4, 8, 16}, p in {.05, .10, .20, .30, .40, .60}, W in {2, 5, 10, 20}; 96 points. Per language the plant is the grid point whose three band ratios, averaged over three held-out windows (windows 20, 21, 22 of |A|+|B| units, respelling seeds 100, 101, 102), have the smallest max |log(band / target)| against the target (1.245, 1.425, 1.245), the Voynich's A and B means. The plant is fixed from this before calibration and printed with the closest grid points' band ratios in `plant.md`. It is reported whether all three bands fall in 1.2-1.5. The issue asks for that range. A probe on the same windows with a wider grid (k to 16, p to .9, W 1-20) found no point in range for Latin or Arabic and 9 for Tagalog, so the closest point stands in where none is in range, and the shortfall is reported.

## Candidates

The five schemes of each language (word, letter, chunk 1-2, chunk 2, chunk 3), capped at 60,000 units as T488. Settings grid: T488's 113 points (k in {1, 2, 4, 8, 16, 32, 64, 128}, p in {.3, .6, .8, .95}, W in {2, 5, 10, 20}) plus the weak habits p in {.05, .10, .20, .40} at the same k and W: 225 points. The plant grid is inside it. Respelling seed 1.

## Calibration (control)

- 20 replicates per language: consecutive, non-overlapping windows 0-19 of |A|+|B| units, planted with the language's plant, respelling seed 100 + i. The first |A| words are the fit part, the rest the held-out part.
- A candidate point is considered when its type count is within 25% of both texts (T488's type-count rule, applied with the planted A and B as the targets).
- Fit: among those points, the least sum of squared log deviations over the tested statistics against A. Survive: every deviation against B at most tol.
- Tolerance grid for tol, one value for all statistics: .05, .075, .10, .125, .15, .20, .25, .30, .35, .40, .50, .60, .80, 1.0 (14 values).
- A tol qualifies when in every language the true scheme (chunk 2) survives in at least 16 of 20 and each other scheme in at most 4 of 20. Chosen: largest margin, min over languages of (true - 16, 4 - worst wrong), ties to the smaller tol.
- Table per language, per statistic set: true and wrong survivors at every grid value (`control.md`). The plant's own settings are shown as a further row.
- The decision is on `type`. `bands` is the reference (T488's rule at a weak plant). `mass` is exploratory and never starts a screen.
- If no tol qualifies on `type`: control-failed. Stop, report the closest tol, score no pair.

## Screen (only if `type` qualifies)

The 479 pairs that pass the type-count rule in `results/t488/gate_all.tsv`, each fitted on Voynich A and judged on B with the frozen tol. Survivors are listed. If a projected screen on 6 workers is over 3 hours, stop after calibration and report its rate.

## Data and run

`dl/bible-corpus/bibles` is a clone of the public bible-corpus (108 files), made because this machine's `dl/bible` holds only 17. Latin, Arabic and Czech compare byte-equal with `dl/bible`. 6 workers at `nice -n 10`, detached with `caffeinate`. Writes only `scripts/t508_*` and `results/t508/`.

## Outputs

`plant.json`, `plant.md`, `control.json`, `control.md`, `planted_{Latin,Arabic,Tagalog}.lines.jsonl`, `screen.tsv` if run, `t508.md`, `t508.svg` (decile ratios of Voynich A, B and the three planted texts).
