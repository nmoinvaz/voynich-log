# T1791 plan: does F1871's German fit to Currier B come from glyph-neighbor order (#1397)

Fixed before any value. The rule is the issue's. Choices it leaves open are marked **(choice)**.

The issue's rule solves the manuscript and its surrogates under the user's approval, only to compare H. No passage is translated, and no key or assignment is written.

## As T1786 at 010f2074

`scripts/t1784_lib.py`, `scripts/t1786_lib.py` and `scripts/surrogate_junction.py` are imported unchanged (`git diff 010f2074 -- scripts/` is empty).

| item | value |
|---|---|
| language model | `L.Model("German")`: bigrams of the 300 commonest words |
| solver setting | lambda 1, 20,000,000 moves, t0 30, t1 1 |
| restarts | 8, seeds 1777 to 1784 |
| split | odd folios fitted, even folios scored |
| H | held-out gain over the rank key, at the restart with the best objective on the fitted folios |
| spread | largest minus smallest H over the restarts |
| solver build | `voynich-log-wt/recount/t1777/solver/target/release/anneal`, sha256 `40b437cf10e19e21137732d30c7c1d128866a1fc194644953d85a7b6bc1054cf`; `solver/` source last changed at 73d38a1c, the same on origin/main |
| inputs | `dl/ivtff/ZL3b-n.txt` and the Bible texts, hashes asserted equal to `results/t1786/score.json` |

## Texts

* Loader: `surrogate_junction.raw("B")`, ZL3b paragraph lines of Currier B as raw glyph words.
* V: `T.voynich("B")`, those words under T1777's merge.
* J1 to J5: `merged(swap(raw("B"), k))`, k = 1 to 5.
* `swap` exchanges words only among words of the same first glyph, last glyph, line position (only, first, last, mid) and folio parity. `check()` is asserted on every surrogate, planted ones included.
* What `check()` keeps: line lengths, each parity half's word counts, and the glyph pairs as counts over the whole text. The pair across each space is kept place by place, since each place keeps its word's first and last glyph.

Because each parity half keeps its word counts, V and every J_k have the same 300 families and the same rank key. So the share of tokens keyed can differ only through which words land on even folios, which `swap` does not change. It is expected to be equal in all six.

## Order of runs

1. **Reproduction** (`t1791_repro.py`): V's German H equals `results/t1786/score.json` (.901296) within 1e-9. Otherwise stop.
2. **Gate** (`t1791_gate.py`), committed and pushed before any surrogate of the manuscript is solved.
3. **Score** (`t1791_score.py`): German V against J1 to J5, deciding. Then Latin and Italian on the same texts, beside. The script refuses to run unless the gate passed.

## Rule

For a text X with surrogates J1 to J5: d_k = H(X) - H(J_k), and spread_k is the larger of the two texts' spreads.

| outcome | condition |
|---|---|
| refuted (the candidate survives glyph-neighbor order) | d_k > spread_k for all 5 |
| supported (glyph-neighbor order explains it) | H(X) at or below the highest H(J_k) |
| undecided | otherwise |

The verdict is the outcome of German V.

## Controls

Planted German: `surrogate_junction.plant_raw(model.stretch["gate"], T.take(raw("B"), 11000), T.chain(), seed)`, seeds `1791-German-7`, `1791-German-8`, `1791-German-9`.

| control | text | surrogates | pass bar |
|---|---|---|---|
| positive | each planted text | `merged(swap(spelled, k))`, k = 1 to 5 | outcome refuted, in 3 of 3 seeds |
| negative | J0 = `swap(spelled, 0)` of each seed **(choice: "null J0 in 3 of 3" read as one J0 per planted seed)** | `merged(swap(J0, k))`, k = 1 to 5 | outcome not refuted, in 3 of 3 seeds |

The gate passes only if both rows pass.

## Abstain conditions

* Reproduction misses: stop, no verdict.
* Gate missed: **control-failed**. No surrogate of the manuscript is solved.
* An assertion fails (`check()`, fewer than 300 families, a family too rare for the start table, the solver not starting at the rank key): stop and report.

## Beside, not deciding

* Latin and Italian under the same rule, on the same V and J1 to J5.
* The share of held-out tokens keyed.
* For each J_k, the share of tokens whose word differs from the word at the same place. Reported for raw spellings and for merged families **(choice: the rule does not say which)**.

## Limit, known in advance

The surrogates move words across lines and pages of one parity, so they also remove line and page vocabulary. A refuted outcome does not by itself separate word order from that. T1786's line shuffles, which keep each line's words, bear on the line part.

## Runs

Gate and score each run twice, with `PYTHONHASHSEED` 0 and 1, and the outputs must be byte-identical. Nothing in these runs is meant to depend on set order, so seeds 0 to 4 are not used. Reproduction runs once. At most 2 solver processes, nice 10. Python 3.14 standard library.

## Power

The issue's forecast (`results/t1786/surrogate_forecast.md`, dev stretch) has planted H 1.91 against surrogates near .60, and a null below its surrogates. The gate uses the gate stretch and three new code tables, so it is not the forecast rerun.
