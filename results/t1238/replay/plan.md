# T805 plan: is B's three-word excess carried by a few strings or many? (exploratory)

Issue #408, branch runs/i408-t805 from origin/main. Runner dh170. Frozen before calibration, the gate, the placebos and any observed B R. Script: `scripts/t805_strings.py` (selftest, time, calibrate, gate, placebo, score). It reuses T790's loader, page filter, stream, Eulerian trail, percentile (`scripts/t790_phrase.py`) and T795's Timm layout pour (`scripts/t795_timm.py`) unedited.

## Rule (issue body, with the fills below)

Exploratory. Restated:

* Readings: ZL3b-n and IT2a-n. Units: T790's B cell (59 pages). A is the beside and a placebo.
* X is T790's cross-page slot count (slots whose three-word string occurs on another page of the cell). D is the number of distinct strings among those slots. R = X / D. `score` asserts X equals `P.stat`'s.
* Null: T790's, each page a random Eulerian trail of its own word-pair graph, same line breaks. 1,000 bases per reading from `random.Random(805)`. Bar: 95th percentile (linear) of R. Above means strictly above.
* Concentrated plant: 3 strings from the cell's slots (T790's pool), written over every page at a rate, non-overlapping, left to right. Spread plant: M strings, each copied once into one other page.
* Gate (20 planted bases each, drawn after the 1,000 bases from the same stream, fresh trails per planted base, 16 of 20 needed): the concentrated plant must put R above its bar; the spread plant must leave R not above its bar.
* Placebos on real text, committed with the gate: T795's 20 Timm texts poured into the reading's B layout, each against its own null (1,000 bases); R above its bar in at most 3 of 20. A's pages in each reading against A's own null: R not above its bar.
* Calls, both readings agreeing (else mixed): few-strings (R above its bar in both), many-strings (R not above in both, every gate and placebo passed), untestable. Interpretation (formula, copying, session, topic) stays in the report.
* Beside, no verdict: the slots held by the five commonest cross-page strings; slots whose string is one word repeated. Each is reported with the observed count, null mean and bar.
* If the concentrated gate is found in fewer than 16 of 20 in either reading, stop before any observed B R and report untestable.

## Fills made while writing the script (the rule left them open)

1. Plant sizes are calibrated on separate bases (ten paired bases from `random.Random(8050)`, the plant seeded `8050 + base index`) to add the filed excess to X (ZL3b +24, IT2a +15). Concentrated: the rate, 10 bisection steps on [0, .02]. Spread: M is the count in 1..target whose mean added X is nearest. `calibrate` writes `calib_READING.json`, committed before the gate.
2. The spread plant draws its strings from slots whose string occurs once in the cell, and writes each at a random free position (no line break, no overlap with an earlier write) of a random other page. Each copy adds two cross-page slots and one distinct string. The issue's "about 12 in ZL, 8 in IT2a" is the result of the calibration.
3. The spread gate counts as passed when R is not above its bar in 16 of 20. A failed spread gate, like a failed concentrated gate or a failed placebo, makes the call untestable and `score` computes no observed B R. Only the concentrated failure was named in the issue.
4. Placebo bars: each Timm text and A have their own 1,000 null bases. Timm texts are poured as in T795 (page order from the first word, `scripts/t795_timm.poured`). A uses T790's A pages in each reading. Observed R of Timm and A is computed in the `placebo` phase, committed with the gate, before any observed B R.
5. The optional placebo (B strings swapped between two pages of unequal length) is not run. R does not use page labels, and a swap changes the pair graphs and so the null, so "R unmoved" has no clear form.
6. Beside statistics: top5 is the sum of cross-page slots over the five commonest strings; rep is the cross-page slots with all three words equal. Bar and null mean are the 95th percentile and mean over the same 1,000 bases.
7. The time check ran 200 null bases once per reading with nothing written: 12.7 s ZL3b, 12.6 s IT2a. Expected total: gate about 1.5 min per reading, placebos about 15 min per reading at four workers.

## Order of work

1. Commit this plan, `plan.sha256` and the script. `selftest` passes and mutants fail it.
2. Run `calibrate`, commit `calib_*.json`.
3. Run `gate` and `placebo` for both readings. Commit the gate and placebo files before any observed B R.
4. Run `score`, which stops with untestable when a gate or placebo failed. Then the report with every table and one SVG, reruns checked byte-identical.
