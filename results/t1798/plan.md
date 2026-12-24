# T1798 plan: junction weighting on held-out manuscript pages

Written before any manuscript page was scored. Issue #1406 fixes the rule.

## Question

A copying scribe reads only the odd pages of a section and writes each even page from the real page before it. Does weighting its first glyphs by the junction ratio make it predict the even pages better than redrawing them without the weight?

## Seen beforehand

- `results/heldout_junction_forecast.md`: planted targets at seeds 97 to 101, both sections. No manuscript page. It includes the gate's own rows (seeds 98 and 100, beta 0 and 2), and they pass. The gate here reruns them. It checks that code and data still give them; it is not a fresh test of the method.
- T1794 and T1795 (`results/t1794/`, `results/t1795/`) scored this scribe on traits of the manuscript. There it read every page it was scored on.
- No manuscript page has been scored by this held-out score.

## Code and data

- `scripts/heldout.py` and `scripts/copyjunction.py`, imported, not edited (`git diff cae55922` on both is empty).
- `scripts/heldout_junction_forecast.py` at cae55922, imported for the candidate betas and seeds.
- S79 modules: `~/Source/voynich-research` at 816e49d, read only.
- Manuscript: ZL3b-n.txt, sha256 bf5b6d4a…. `heldout.manuscript` reads the copy in `~/Source/voynich-research`. It is identical to `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.
- Runner: `scripts/t1798_run.py`, run by `scripts/t1798_run.sh`.

## Units

- Sections: Currier A and Currier B. Both decide.
- Pages: `heldout.manuscript(mods, section)`, the S79 reading: pages of that `$L` language, paragraph loci only, first reading of each bracket, a word with an unreadable glyph left out.
- Fit pages are the 1st, 3rd, 5th, … of the section's page list (`heldout.halves`). Scored pages are the 2nd, 4th, …. This is list order, not folio parity.
- The page before a scored page is the previous one in the same list. It can sit several folios back.
- The page lists by folio are in `units.json`.

| section | pages | fit pages, words | scored pages, words |
|---|---:|---:|---:|
| A | 114 | 57, 5777 | 57, 5417 |
| B | 83 | 42, 11333 | 41, 11706 |

## Candidates and statistic

- The scribe: `heldout.Scribe` on the fit pages only: their layout, 147 commonest words and junction counts. No refit.
- A candidate at beta writes each scored page with `heldout.continued`: the real page before it gives the memory and the line lengths. c is 1.
- Deciding candidates: redraw only (beta 1e-9), beta 1 and beta 2.
- Seeds: 11 to 15.
- A seed's gap: bits per symbol on the scored pages of a glyph 4-gram Kneser-Ney model trained on the candidate's pages, less the same model trained on the fit pages.
- A candidate's gap: the mean over the five seeds. Spread: largest less smallest.
- D = gap(redraw only) − min(gap beta 1, gap beta 2).

## Decision rule

- Supported: D ≥ .015 in both sections.
- Refuted: D ≤ .005 in both.
- Otherwise undecided.

## Controls (the gate)

The target is `Scribe(all pages of the section).write(beta, 1, seed)`, taking the manuscript's place. The candidates, halves and statistic are the same.

| control | target beta | target seeds | pass bar |
|---|---:|---|---|
| positive | 2 | 98, 100 | at each seed, D ≥ .015 in both sections |
| negative | 0 | 98, 100 | at neither seed is D ≥ .015 in both sections |

The gate passes if both bars are met. It is run and committed before any manuscript page is scored.

Before the gate, `heldout.selftest()` runs: the model sums to 1, and the memory variant with no memory writes what `copyjunction.fabriquer` writes.

## When to abstain

- The self-test fails: stop and report.
- A gate D or gap differs from the forecast's row at 5 decimals: stop and report. Code or data has moved.
- The gate misses a bar: control-failed. The manuscript is not scored.
- Two runs differ in any byte: stop and report.

## Beside, not deciding

- Every candidate's gap, spread and seed values.
- Beta 0 without the step, in both sections.
- The edge-set betas of T1795: 1 in A, which is a deciding candidate already, and 1.25 in B.
- D seed by seed.
- The lowest candidate gap against the .22 to .32 that a target of the true model leaves.

## Choices the rule left open

- **Page order and parity.** As above: list order.
- **Loader path.** The copy `heldout.manuscript` reads, not `dl/`. Same bytes.
- **Per-seed values.** `heldout.cgap` is called once per seed and the five means are averaged. It is the same computation.
- **Rounding.** Stored floats are rounded to 9 decimals. Bars are applied to the stored values.
- **Hash seed.** No value here depends on set order (only the size of a set is used). Both steps run under `PYTHONHASHSEED` 0 and 1 and are compared byte for byte. Seed 0's output is committed.

## Runs

Python 3.14, standard library only, sections A and B side by side at `nice -n 10`, 2 processes. `scripts/t1798_run.sh STEP <scratch>`, STEP being `gate` then `manuscript`.

## Limits known in advance

- Beta 1 and 2 are not told apart: D takes the better of the two. Taking the better also leans D slightly up when neither helps. The negative control sees that.
- The scribe family's settings are T287's, tuned on Currier B's S79 measures.
- A supported reading says the junction predicts held-out glyphs, not that this scribe wrote the text.
- The junction step takes its ratio and first glyphs from the fit pages.
