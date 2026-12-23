# T1599: blind recount of T058

**Verdict: supported.** All 26 deciding rows pass, and T058's call (refuted) follows on its verses.
The call does not hold on every other choice of verses (exploratory, below).

## Judged values

Share is across excess over within excess. "Own" is the mean of 200 within samples with the exact
shuffle expectation. "Replay" is my code on the reviewed code's own draws.

| Language | Within: T058 / own | Across: T058 / own | Share: T058 / own | Own share 5th-95th | Samples below 30% |
|---|---|---|---|---|---:|
| Latin | +0.020 / +0.030 | +0.013 / +0.013 | 64% / 41.5% | 31.7-57.0% | 3 of 200 |
| Italian | +0.099 / +0.090 | +0.034 / +0.034 | 34% / 37.3% | 32.0-44.7% | 0 of 200 |
| Vietnamese | +0.203 / +0.206 | +0.040 / +0.041 | 20% / 19.7% | 17.1-22.2% | 200 of 200 |
| German | +0.086 / +0.075 | +0.040 / +0.040 | 47% / 52.6% | 45.1-61.3% | 0 of 200 |
| Finnish | +0.017 / +0.018 | +0.013 / +0.015 | 79% / 85.6% | 62.9-139.9% | 0 of 200 |

- Verse ends: 5,999 in all five, as reported.
- Replay: 15 of 15 printed values identical.
- Negative control: 15 of 15 targets moved by two tolerances fail.
- The last two columns repeat the reviewed procedure (one sample, 5 shuffles) 200 times.

## What disagrees with the text

1. Latin's 64% is a high draw. It lies above the 95th percentile of the reviewed procedure.
   The 200-sample mean is 41.5%. It passes because the plan allows 4 standard errors.
2. "Only Vietnamese falls below 30%" depends on taking the first 6,000 verses.
   This is exploratory: run after the verdict's toggles showed it, with no frozen rule.

| Verses | Latin | Italian | Vietnamese | German | Finnish | Below 30% |
|---|---:|---:|---:|---:|---:|---:|
| 1-6,000 | 40.2% | 37.8% | 19.7% | 51.7% | 81.6% | 1 |
| 6,001-12,000 | 20.6% | 27.1% | 6.5% | 29.5% | 58.9% | 4 |
| 12,001-18,000 | 38.6% | 11.4% | 10.9% | 36.0% | 40.4% | 2 |
| 18,001-24,000 | 49.0% | 9.5% | 8.4% | 13.1% | 36.6% | 3 |
| 24,001-30,000 | 45.0% | 30.4% | 4.4% | 10.5% | 38.9% | 2 |
| Whole Bible | 29.2% | 21.2% | 5.1% | 22.1% | 25.4% | 5 |

   Each share uses the exact across excess and the mean of 20 within samples.
   Uncertainty from the choice of verses is not estimated.
   Under the plan's call rule, "refuted" holds in blocks 1, 3 and 5 only.
3. F051 says the Voynich line break (-9% to 6%) cuts deeper than every verse boundary.
   Vietnamese keeps 5.1% over the whole Bible and 4.4% in the fifth block, inside that range.

## Unstated steps

The report and task row do not state these. The reviewed code's convention is judged.
`toggles.csv` has each variant on the reviewed draws.

| Step | Convention taken | Effect of the other choice |
|---|---|---|
| Verses | First 6,000 `<seg>` in file order | Whole Bible: all five below 30% |
| Files | The plain XML, not `-tok` | Vietnamese-tok: no change to 20% |
| Segment reading | Regex over raw XML, then `html.unescape` | Not rebuilt: an XML parser gives all 15 printed values |
| Normalization | NFC (blind: none) | None: same. NFD: within and across move, gates do not |
| Words | Letters and combining marks (blind: letters) | Letters: same. Whitespace split: no language below 30% |
| Edge glyph | One code point | As blind |
| Across pairs | All consecutive verses, chapter and book ends too | Same chapter only: Latin 88%, Finnish 106% |
| Shuffle | Second letters of the same pairs, 5 shuffles, seeds 0-4 | 200 shuffles: Finnish 92% |
| Within sample | One `random.Random(1).sample` | Seed 3: Latin 36%, Finnish 54% |
| Call | At least 3 of 5 keep 30% or more (plan.md) | 4 of 5 keep it |

The blind reading and the reviewed conventions give the same numbers to 4 decimals.
No Voynich text is read, so the change to `{...}` loading does not apply.
The Voynich's -9% to 6% is quoted from T056, not recomputed.
Nothing depends on set or dict order, so no hash-seed spread was run.

## How independent

- plan.md (dd5edf2b) and the blind counts (681877e1) were pushed before the reviewed code was read.
- The first blind run had a bug: across pairs held whole words, not their edge letters.
  I saw it because the across values were far from T058's. The fix only restores reading rule 3 of
  plan.md, and was made before the blind counts were committed.
- Exposure: in earlier sessions I read t045_separators.py, which T058 imports, and other ledger
  scripts. The edge MI here is written from the definition, not imported.
- One grep also showed rows outside the rule's sources (listed in plan.md).
- results/t1548/ was not opened.

## Run

From the repo root: `bash scripts/t1599_run.sh OUT` (about 15 minutes, Python 3.10 standard library).
Two runs are byte-identical.

| File | Content |
|---|---|
| `recount.json`, `recount.log` | Judged values |
| `checks.csv`, `compare.log` | The 26 deciding rows |
| `toggles.csv` | Each unstated convention |
| `sensitivity.csv` | 200-sample gates, verse blocks |
| `blind/` | Counts pushed before the code was read |
| `blind_rerun/` | The blind reading under the final script: same values |
