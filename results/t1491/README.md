## T1491: does an independent recount reproduce T592's split share by sample size?

Verdict: **supported**. All 71 deciding checks pass and none of the 162 checks fails. Both controls pass.

Plan: `plan.md` (sha256 in `plan.sha256`, taken before the first count; the sprite cannot commit, so the
coordinator commits it). Checks: `checks.csv`. Counts: `counts_*.json`. Judge summary: `judge.json`. Parse axes:
`axes.csv`. Scripts: `scripts/t1491_{load,share,count,judge,axes}.py`, Python standard library only.

### What was done

The Voynich A and B running text was rebuilt from `ZL3b-n.txt`. Split share was counted on page-order samples and on
20 random-page draws (`Random(592)`, 4 sizes plus the whole section) for Voynich A and B and for the 22 model texts
in `results/t581/` and `results/t590/`, read as data. The model texts were cut into pages from their `layout.json`.
No t592 or t252 script was read or run before the counts were saved.

### Result

| Deciding row | Target | Own | Rule | Result |
|---|---|---|---|---|
| Words, A / B | 11,194 / 22,996 | 11,194 / 22,996 | exact | pass |
| Hapax types, A / B | 2,199 / 3,229 | 2,199 / 3,229 | exact | pass |
| Whole split share, A / B | 33.2 / 41.2% | 33.24 / 41.19% | exact | pass |
| Control 1: whole values of 22 texts | controls.md, verdict.json | all equal (2 decimals; 1e-12) | exact | pass |
| Control 2: words shuffled within pages | unchanged | unchanged in page order and 20 draws x 4 sizes, 22 texts | exact | pass |
| Voynich page order, 1k..whole, A and B | 11.8 17.5 25.0 33.7 33.2 / 8.1 11.7 20.2 29.0 41.2 | same to the last digit | exact | pass |
| Random pages, Voynich A, 1k/2k/4k/8k | 8.2 16.2 23.7 31.3 | 8.23 16.23 23.71 31.25 | 4 SE | pass |
| Random pages, Voynich B | 8.1 12.5 19.3 25.9 | all round to the printed digit | 4 SE | pass |
| Random pages, T581 A and B, 4 sizes and whole | 1.9 3.8 7.0 18.1 25.3 / 1.8 2.9 6.6 17.4 41.9 | all round to the printed digit | 4 SE | pass |
| Slope per doubling | 7.3, 7.3, 6.6, 8.9, 8.3, 10.5 | 7.30, 7.31, 6.60, 8.87, 8.30, 10.49 | 4 sqrt(2) SE | pass |
| Size-dependent call, 6 texts or sets | A: random yes, page order no; the rest yes | same | call | pass |

Exploratory rows (checked, not deciding) also pass: T590 cells, page order of the model sets, lowest and highest
single values, 4,000-against-whole percentages, ratios over the Voynich, crossings (own 21,278 and 9,736 words against
"about 21,200" and "about 9,700"; none for T581 A and T590 A), and the common/split-one-off counts.

Notes on how strong the match is:

- With the literal reading of the plan (fresh `Random(592)`, 20 shuffles of the page-index list, nested sizes) all
  1,760 per-draw values equal those in `results/t592/t592.json` to 1e-12. The 4 SE tolerances (for example 3.0
  points at 1,000 words) did not decide any pass. The match is exact.
- Voynich A page order at 4,000 words is -24.94% against the whole section, 0.06 points inside the 25% line, as the
  report says. A 0.1-point change in that sample would flip the page-order call. The random-page call, which decides,
  is -28.7%.
- The task row says the scribes' slopes run "6.6 to 10"; the report and F664 print 10.5 (T590 B, own 10.49). The row
  is a rounding slip. 10 is still within the slope tolerance (0.52), but the printed value is 10.5.
- Slopes use each set's own median whole-section word count as the last x. The reviewed code reads the section's
  Voynich count. The difference is under 0.01 point per doubling.

### Loader as logged against committed

The values reproduce with `{...}` letters **kept**, which is the committed loader (after T796). Deleting them does not
reproduce: the whole-section split share becomes 35.68% in A and 42.31% in B (2,133 and 3,179 hapax types; 11,232 and
23,039 words), and only 77 of 114 and 55 of 82 page word counts match. No logged-loader reading was needed. Random-page
means at 4,000 words under letters deleted are 24.6% (A) and 19.5% (B), against 23.7 and 19.3 printed, for reference.

### Unstated steps

The report and task row do not state these. Each was settled by matching the per-page word counts in
`results/t590/pages.json` (196 pages) and the T252 whole-section anchors. That is calibration to the target, so
the word, hapax and whole-share rows confirm the loader and do not test it. The draws, page-order values and slopes
were not tuned. After the counts I read the reviewed loader (`scripts/t130_133.py` `zl_lines`) and it makes the same
choices on every axis.

| Step | Settled reading | Alternative tried | Effect of the alternative (A / B) |
|---|---|---|---|
| Running text | loci of type P (paragraph lines, P0 Pt Pb) | add labels and rings; add circle lines | words 11,462 / 23,182 and B share 42.14%; circles: B 23,183 words, 41.08%; page counts fail |
| `,` (uncertain space) | splits words | joins | words 10,387 / 21,366; share 30.71 / 35.45% |
| `<->` drawing gap | splits words | joins | 10,672 / 22,782 words; 32.29 / 40.68% |
| `<~>` | joins (tag deleted) | splits | B 23,002 words, 41.27%; page f34r off by 6 |
| `[a:b]` | first reading | second | 11,191 / 22,980 words; 33.88 / 41.22% |
| `{...}` | letters kept | letters deleted | 35.68 / 42.31% (see above) |
| Words with `'` | dropped | apostrophe deleted, word kept | 11,231 / 23,041 words; 33.48 / 41.05% |
| Words with `?` or `@NNN;` | dropped | kept | 11,298 / 23,098 words; 31.78 / 40.05% |
| Glyph units | cth ckh cph cfh ch sh, other letters single | not varied | |
| Page order | order of `ZL3b` pages with `$L=A` or `$L=B` | not varied | matches `pages.json` page list |
| Sample cut | first page that brings the sample to the size or over | not varied | |
| Model page cut | `layout.json` page -> paragraph -> words per line, over `lines.jsonl` | not varied | |
| Shuffle seed | `Random("shuffle 1491 <name>")` (the plan names no seed) | | no effect: share depends on counts only |

Plan defects, not failures: the report does not name its loci types, its handling of `,`, `<~>`, `'`, `?` and
`@NNN;`, its random-page seed per text, or the x used for the whole section in the slope.

### Hash seeds and repeat runs

Counts were written with `PYTHONHASHSEED` 0 to 4 and are byte-identical. A second full run (counts, checks, judge,
axes) is byte-identical to the first. The share uses set membership only, so no value depends on set order.

### Failing cases

None. `checks.csv` lists a `where` column that would hold `file:line` for any failure; it is empty.

### What this does not show

It does not test why the share falls with fewer words. The report's reading (a fixed 5-count line moves fewer words
over the line in a small sample) is a reading of the definition, and so is the one-line account here. This recount
does not use a different transcription, so it checks T592's arithmetic and its loader, not the measure.
