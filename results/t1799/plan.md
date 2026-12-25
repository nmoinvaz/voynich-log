# T1799 plan: junction weighting on held-out manuscript pages, halves swapped

Written before any manuscript page of this split was scored. Issue #1407 fixes the rule.

## Question

A copying scribe reads only the even-numbered pages of a section and writes each odd-numbered page after the first from the real page before it. Does weighting its first glyphs by the junction ratio make it predict those pages better than redrawing them without the weight?

## Seen beforehand

- T1798 (#1406, `results/t1798/`): the other split on the manuscript. D +.0148 in A and +.0134 in B, undecided. It scored the pages this task fits on, and fit on the pages this task scores.
- `results/heldout_junction_swap_forecast.md`: planted targets on this split at seeds 97 to 101, both sections. No manuscript page. It includes the gate's own rows, and they pass. The gate here reruns them. It checks that code and data still give them; it is not a fresh test of the method.
- T1794 and T1795 (`results/t1794/`, `results/t1795/`) scored this scribe on traits of the manuscript. There it read every page it was scored on.
- No manuscript page of this split has been scored by this held-out score.

## Code and data

- `scripts/heldout.py`, `scripts/copyjunction.py` and `scripts/heldout_junction_forecast.py`, unchanged (`git diff 6b650538` on the three is empty).
- S79 modules: `~/Source/voynich-research` at 816e49d, read only.
- Manuscript: ZL3b-n.txt, sha256 bf5b6d4a…. `heldout.manuscript` reads the copy in `~/Source/voynich-research`. `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` has the same sha256.
- Runner: `scripts/t1799_run.py`, run by `scripts/t1799_run.sh`. Tables: `scripts/t1799_report.py`.

## Units

- Sections: Currier A and Currier B. Both decide.
- Pages: `heldout.manuscript(mods, section)`, the S79 reading: pages of that `$L` language, paragraph loci only, first reading of each bracket, a word with an unreadable glyph left out.
- `heldout.halves(pages, swap=True)`, in list order, not folio parity. Fit pages are the 2nd, 4th, 6th, … of the section's page list (0-based positions 1, 3, 5). Scored pages are the 3rd, 5th, 7th, …. The first page is neither fit nor scored.
- The page before a scored page is the previous one in the same list, a fit page. It can sit several folios back.
- The page lists by folio are in `units.json`.

| section | pages | fit pages | fit words | scored pages | scored words |
|---|---:|---:|---:|---:|---:|
| A | 114 | 57 | 5417 | 56 | 5570 |
| B | 83 | 41 | 11706 | 41 | 11244 |

## Candidates and statistic

- The scribe: `heldout.Scribe` on the fit pages only: their layout, 147 commonest words and junction counts. No refit.
- A candidate at beta writes each scored page with `heldout.continued(..., swap=True)`: the real page before it gives the memory and the line lengths. c is 1.
- Candidates: redraw only (beta 1e-9), beta 1 and beta 2. No others.
- Seeds: 21 to 25.
- A seed's gap: bits per symbol on the scored pages of a glyph 4-gram Kneser-Ney model trained on the candidate's pages, less the same model trained on the fit pages.
- A candidate's gap: the mean over the five seeds. Spread: largest less smallest.
- D = gap(redraw only) − min(gap beta 1, gap beta 2).

## Decision rule

- Supported: D ≥ .015 in both sections.
- Refuted: D ≤ .005 in both.
- Otherwise undecided.

This reading stands on its own. T1798's undecided stands whatever it reads.

## Controls (the gate)

The target is `Scribe(all pages of the section).write(beta, 1, seed)`, taking the manuscript's place. The candidates, halves and statistic are the same. `scripts/heldout_junction_forecast.py A swap` and `B swap` are run unchanged; the gate reads target seeds 98 and 100 from their rows.

| control | target beta | target seeds | pass bar |
|---|---:|---|---|
| positive | 2 | 98, 100 | at each seed, D ≥ .015 in both sections |
| negative | 0 | 98, 100 | at neither seed is D ≥ .015 in both sections |

The gate passes if both bars are met. It is run, committed and pushed before any manuscript page is scored.

Before the gate, `heldout.selftest()` runs: the model sums to 1, and the memory variant with no memory writes what `copyjunction.fabriquer` writes.

## When to abstain

- The self-test fails: stop and report.
- A gate row differs from its row in `results/heldout_junction_swap_forecast.jsonl`: stop and report. Code or data has moved.
- The gate misses a bar: control-failed. The manuscript is not scored.
- Two runs differ in any byte: stop and report.

## Beside, not deciding

- Every candidate's gap, spread and seed values.
- D seed by seed.
- T1798's D and gaps in each section.
- Where each D falls among the forecast's planted D values on this split.
- Pooling the two splits' D is exploratory and is not done.

## Choices the rule left open

- **Page order and parity.** As above: list order. "Even-numbered" and "odd-numbered" are 1-based places in the list.
- **Loader path.** The copy `heldout.manuscript` reads, not `dl/`. Same bytes.
- **Per-seed values.** `heldout.cgap` is called once per seed and the five values are averaged. It is the same computation as one call with five seeds.
- **Gate rows.** A row matches if its line is identical to the forecast's line. All 30 rows run are compared, not only the 4 per section the bars read.
- **Rounding.** Manuscript floats are stored rounded to 9 decimals, and bars are applied to the stored values. The gate applies bars to the forecast script's 5-decimal values.
- **Hash seed.** No value here depends on set order (only the size of a set is used). The gate runs under `PYTHONHASHSEED` 0. The manuscript runs under 0 and 1, compared byte for byte; seed 0's output is committed.

## Runs

Python 3.14, standard library only, sections A and B side by side at `nice -n 10`, 2 processes. `scripts/t1799_run.sh STEP <scratch>`, STEP being `gate` then `manuscript`.

## Limits known in advance

- Beta 1 and 2 are not told apart: D takes the better of the two. Taking the better also leans D slightly up when neither helps. The negative control sees that.
- The scribe family's settings are T287's, tuned on Currier B's S79 measures.
- The first page is not scored.
- The two splits score the same manuscript, so this is not an independent replication of T1798.
- A supported reading says the junction predicts held-out glyphs, not that this scribe wrote the text.
- The junction step takes its ratio and first glyphs from the fit pages.
