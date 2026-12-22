# T686 plan: Timm's generator in its own lines, through T677's gate and score

Issue #288. Written and committed before any observed pair count, same-opening ratio or MI of the longer text.
Already known for the first 1,200 lines, from T677: 13 powered pairs of 64 eligible (set aside), same-opening O/E 1.036.

## Rule (from the issue, fixed)

- Fails if the port check fails or fewer than 16 pairs are powered.
- Shared with a copying generator if it has 7 or more excess pairs after the amendment.
- Voynich-specific against it if it has fewer than 3.
- Mixed otherwise.

## Generator

T458's port, `scripts/t458_selfcite.py`, unchanged, Timm's default settings. Its glyph tables are read from
`Glyph.java` at his commit a6ede2202dd7ad6285ce2c007bf22c2a0e7709b7
(sha256 130222af0e736a79dbfa507b24d0a2d182169ece6899ea64ac9147fc11c5169e). `dl/timm_gen` is missing on this machine,
so the file was fetched into scratch; `voynich-research` vendors the same bytes.

**Text:** seeds 19, 1, 2, 3 in T458's order, each a run of 1,200 lines: 4,800 lines.

Why not one longer run, or T458's 2,800-line runs: the program closes a paragraph on the last line it is asked for.
A seed 19 run of 2,800 or 4,800 lines differs from the stored file at line 1,200, so it cannot pass the byte check.
This was seen while writing the plan; it involves no pair count.

**Port check:** the seed 19 run equals the text of `voynich_phase6/data/timm_generated_text.txt` (T389's file) byte
for byte, header comments and the closing blank line aside.

**Lines and pages:** each run is cut into its own 29-line pages. A page is a paragraph, as in T389 and T677.
A line's opening is its first glyph, coded by T677's `encode`: the eleven commonest openings of the whole text,
the bench gallows merged into the plain ones, and `other`.

## Gate and score

`t677_gate.gate` and `t677_score.score`, imported unchanged. The gate list is committed before the score runs.
The generated text is never committed; its sha256 is.

## Controls

| Control | Pass |
|---|---|
| Port check | byte for byte |
| First 1,200 lines, coded | classes and paragraphs equal T677's stored entry |
| First 1,200 lines, gate | T677's gate entry again: 13 powered |
| Voynich ZL3b gate | 51 powered, as in T658 |
| Voynich ZL3b, GC2a, IT2a scores | every row equals T658's tables |
| Voynich same-opening O/E | .387 A, .579 B (T677) |
| Voynich opening MI z | 16.15 A, 15.05 B (T586) |

## Beside (does not decide)

- **Own paragraphs.** The same 4,800 lines cut where the generator itself starts a paragraph, and at pages, through
  the same gate and score. The Voynich side uses real paragraphs; this shows whether the page cut matters.
- **Same-opening O/E** at lag one over same-page line pairs (`t677_score.same_opening`).
- **Opening MI z**, T586's definition: opening glyph of a line against the next on the same page, all pairs,
  2,000 within-page shuffles, seed 586. z grows with the number of pairs, so sizes are printed with it.
  Both measures are also printed per seed.

## Output

`results/t686/`: `plan.md`, `check.json`, `gate.{json,md,log}`, `scores.{json,md}`, `tables.md`, `score.log`,
`report.md`. Script: `scripts/t686_run.py`.
