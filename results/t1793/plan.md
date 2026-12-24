# T1793 plan: is Currier B's key-usable word order carried by word-edge glyphs or by line position (#1399)

Fixed before any value. The rule is the issue's. Choices it leaves open are marked **(choice)**.

The issue's rule solves the manuscript and its surrogates under the user's approval, only to compare H. No passage is translated, and no key or assignment is written.

## As T1791 at 53206d6f

`scripts/t1784_lib.py`, `scripts/t1786_lib.py` and `scripts/surrogate_junction.py` are imported unchanged (`git diff 53206d6f` on them is empty).

| item | value |
|---|---|
| language model | `L.Model("German")`: bigrams of the 300 commonest words |
| solver setting | lambda 1, 20,000,000 moves, t0 30, t1 1 |
| restarts | 8, seeds 1777 to 1784 |
| split | odd folios fitted, even folios scored |
| H | held-out gain over the rank key, at the restart with the best objective on the fitted folios |
| solver build | `voynich-log-wt/recount/t1777/solver/target/release/anneal`, sha256 `40b437cf10e19e21137732d30c7c1d128866a1fc194644953d85a7b6bc1054cf`; `solver/` source last changed at 73d38a1c |
| inputs | `dl/ivtff/ZL3b-n.txt` and the Bible texts, hashes asserted equal to `results/t1786/score.json` |

## Texts

* Loader: `surrogate_junction.raw("B")`, ZL3b paragraph lines of Currier B as raw glyph words.
* V: `T.voynich("B")`, those words under T1777's merge.
* JE_k: `merged(swap_by(raw("B"), k, edge_key))`, k = 1 to 5. Words swap only within one folio parity, first glyph and last glyph.
* JP_k: `merged(swap_by(raw("B"), k, place_key))`, k = 1 to 5. Words swap only within one folio parity and line position (only, first, last, mid).
* `check_by()` is asserted on every surrogate, on the manuscript and on the controls.

| kept by the surrogate | JE | JP |
|---|---|---|
| line lengths and each parity half's word counts | yes | yes |
| first and last glyph at each place, so every junction | yes | no |
| which position class each word stands in | no | yes |

Each parity half keeps its word counts, so V and every surrogate have the same 300 families and the same rank key.

## Measure

For a text X: D(X) = mean over k of H(JE_k of X) minus mean over k of H(JP_k of X).

## Order of runs

1. **Reproduction** (`t1793_repro.py`): V's German H equals `results/t1786/score.json` (.901296) within 1e-9. Otherwise stop.
2. **Gate** (`t1793_gate.py`), committed and pushed before any surrogate of the manuscript is solved.
3. **Score** (`t1793_score.py`): German V's JE and JP, deciding. Then the beside values. The script refuses to run unless the gate passed.

## Controls

Both texts carry no message. Their swaps use the same seeds k = 1 to 5 **(choice)**.

| control | texts | pass bar |
|---|---|---|
| positive: edge glyphs carry the order | `junction_text(raw("B"), "1793-gate-edge-s")`, s = 1, 2 | D > .05 for both |
| negative: line position carries the order | `place_text(raw("B"), "1793-gate-place-s")`, s = 1, 2 | D < -.05 for both |

The gate passes only if 4 of 4 pass.

## Rule

German, Currier B.

| verdict | condition |
|---|---|
| supported (the edge glyphs carry the order, not line position) | D > .05 |
| refuted (line position carries it) | D < -.05 |
| undecided | otherwise |

## Abstain conditions

* Reproduction misses: stop, no verdict.
* Gate missed: **control-failed**. No surrogate of the manuscript is solved.
* An assertion fails (`check_by()`, the input hashes, the solver hash, fewer than 300 families, a family too rare for the start table, the solver not starting at the rank key): stop and report.

## Beside, not deciding

* Latin and Italian D on the same texts, with V's H checked against T1786. They have no gate of their own.
* For German, each kind's share of V's excess over T1786's line shuffles: (mean H - S) / (H(V) - S). S is the mean H of S1 to S5 in `results/t1786/score.json`, .60101, which the issue writes as .601 **(choice: unrounded)**.
* H(V) minus the highest H(JE_k).
* Planted German under both swaps: `plant_raw(model.stretch["gate"], T.take(raw("B"), 11000), T.chain(), "1793-German-7")`.
* The standard deviation of H between the 5 surrogates of one kind.
* For each surrogate of the manuscript, the share of raw words that differ from V's at the same place.
* H of each control text itself.

## Limits, known in advance

* A JE slot keeps V's edge glyphs, so the line-position habits of the edge glyphs stay in JE. What JE loses is which word, among those with the same edges, stands at a position. D compares the edge glyph sequence with word choice by position, not with every effect of line position.
* JP swaps within 4 classes and JE within many smaller ones, so JE leaves more words where they were.
* Both move words across lines and pages of one parity, so line and page vocabulary goes.
* One language decides, on 5 surrogates of each kind.

## Power

The issue's forecast (`results/t1786/surrogate_split_forecast.md`, 3 surrogates each) has junction text D +.161 and position text D -.094. The standard deviation of H between surrogates of one kind is .024, so the margin .05 is about 3 standard errors with 5 each.

## Runs

Gate and score each run twice, with `PYTHONHASHSEED` 0 and 1, and the outputs must be byte-identical. Nothing in these runs is meant to depend on set order, so seeds 0 to 4 are not used. Reproduction runs once. At most 2 solver processes, nice 10. Python 3.14 standard library.
