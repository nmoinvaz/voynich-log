# T1280 · Independent recount of T763's rare-glyph loader shift audit

**Verdict: supported.** Every deciding value matches T763 exactly, in ZL3b and IT2a. No draws are involved,
so the tolerance was zero and none of the 27 deciding rows missed.

[Plan](plan.md) · [checks.csv](checks.csv) · [core_counts.csv](core_counts.csv) · [frame_counts.csv](frame_counts.csv) · [controls.txt](controls.txt)

Inputs read from results/t763/ before my counts: plan.md, README.md, counts.csv, F876. Its scripts, logs, flagged.md,
positions.csv and finding_audit.csv stayed closed until the counts were written. Afterward only scripts.csv was opened
(see "After the counts"). Scripts: `scripts/t1280_recount.py`, `t1280_frames.py`, `t1280_checks.py`; standard library only.
Two complete runs gave byte-identical controls.txt, core_counts.csv, frame_counts.csv and checks.csv.

## Deciding rows (ZL3b, shifted / units)

| Row | T763 | Recount |
|---|---:|---:|
| Page opener | 15/196 | 15/196 |
| Paragraph head, A (explicit) | 16/234 | 16/234 |
| Paragraph head, B (explicit) | 7/475 | 7/475 |
| Paragraph head, pooled (explicit) | 23/709 | 23/709 |
| Paragraph head, pooled (T328 rule) | 23/712 | 23/712 |
| Line opener | 29/4,023 | 29/4,023 |
| Line end | 24/4,023 | 24/4,023 |
| Word after drawing gap | 2/733 | 2/733 |
| F084 A explicit leading marker, braceless | 7/234 | 7/234 |
| F124 A adjacent line starts | 29/1,443 | 29/1,443 |
| F159 A title words | 15/210 | 15/210 |
| F203 A second words | 16/190 | 16/190 |
| F296 page transitions | 18/225 | 18/225 |
| F371 A page-first words | 11/114 | 11/114 |
| F373 A herbal paragraph starts | 12/179 | 12/179 |
| F380 herbal page starts, multi-paragraph pages | 10/87 | 10/87 |
| F415 herbal head windows, first position | 11/127 | 11/127 |
| Direct T328 importers | 114 | 114 |
| IT2a shifts, every row above | 0 | 0 |
| Findings over 2% on an input unit | the nine named | the same nine |

Controls ran first and passed: a miniature with a rare word at line start, line end, after a gap and as a
whole line, plus a repeated spelling, matched hand counts on all eight units; identical readers shifted nothing.

Of the 550 rows in counts.csv, 275 reduce to units rebuilt here (first, last, adjacent-last, after, gap pair, head, page,
F084, F159, F203, F296, F373, F380, F415). All 275 match in ZL3b and IT2a. F876's under-bar claims hold: line openers 0.72%, line ends 0.60%, words after a gap 0.27%.

## Unstated steps

The plan and README leave these steps open. Each was taken from the reviewed loader or the finding's own script.
They are plan defects, not failing checks. Numbers are judged under the stated convention.

| Step | Convention used | Effect |
|---|---|---|
| Glyph units (cth ckh cph cfh ch sh), `@ddd;` as one glyph | T328/T621 | Shifts compare physical tokens, so none. Used only for F159 and F203 eligibility |
| Apostrophes (`{c'y}`) | Brace content kept; word rejected by both readers | None |
| `[a:b]` | First reading | None |
| `{..}` | Content kept; dropped entirely in the braceless F084 reader (T086) | F084 only |
| Commas | Split words like dots | None |
| Drawing gaps `<->` | Marker token with its offset as key; flag goes to the first accepted word after it, not the line's first word. T294's reader deletes `<->` | After-gap and gap-pair units |
| `<~>` and other markup | Stripped | None |
| fRos and pages not matching `f\d+[rv]\d?` | Skipped | None |
| Pages with no `$L=A\|B` | Skipped, except in T294's page order | F296 |
| Unit identity | Line key (page, locus number); paragraph keyed by its first line; added and lost units count as shifted | All |
| Page opener | First accepted word on the page | 196 units |
| Page-adjacent pair | Consecutive lines on a page; shifted if either start moves | F124 |
| F296 footer | Last three words of the last paragraph line plus the next page's first three. Label pool excluded: 18/225. With it: 23/225 | Over 2% either way |
| Importer cutoff | Plan gives none; the checkout has one commit. Scripts of tasks with findings up to F852 (README's "852 findings examined"); static `import` or `from` line | 114. Task id <= T760 also gives 114; whole current tree gives 142 |

## Post-run adjustments (exploratory)

- F296's windows-only reading was chosen after the first pass gave 23/225. It follows the README wording.
- The F159 length set excluded the paragraph's first word only after one IT2a denominator (226) differed. No shifted count changed.
- I read counts.csv while coding, so the targets were known. Only these two choices were made after a mismatch.

## After the counts

T763's scripts.csv lists the same 114 scripts as direct importers (links containing `import`). Nothing else of T763's was opened.

## Limits

- 275 of 550 counts.csv rows (breaks, pairs, continuing lines, forms, distinct windows, page-break and others) were not rebuilt.
  The claim that no finding outside the nine has an input unit over 2% holds only over the rebuilt cells.
- The nine "secondary, window or control" findings (F123 F442 F481 F692 F705 F708 F743 F788 F795) were tallied from counts.csv,
  not recounted. F123's cell equals F124's rebuilt cell.
- Scripts are counted at the proxy cutoff, not at 5621a759. The importer figure depends on that cutoff.
- A shifted input does not show that a statistic moves. No study statistic was recomputed.
- Run on a sprite, not surface-laptop-4. The solver was not used.
