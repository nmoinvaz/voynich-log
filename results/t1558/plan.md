# T1558 plan: independent recount of T596

Issue #1161. Written and committed before any count. Sources read: `results/t596/`, `results/t594/t594.md`,
`results/t592/t592.md`, the T252, T592, T594 and T596 rows, F664, F667 and F669, and the header lines of the
transcription file. No t596, t594 or t592 script, import or log was opened.

## What is counted (Voynich B only)

T596 stopped at its control, so only B and its two planted copies are rebuilt.

1. Split one-offs, S, E, D and the bootstrap SE on unplanted B.
2. The same on B with 2% and 5% of adjacent common pairs joined, over all split one-offs and over the planted ones only.
3. Shift of D toward 0, shift / SE, the gate and the verdict.
4. The exploratory table: excess at the true join over all joins, joins that are one-offs, and other joins.

## Parse steps (first pass, from the report's words alone)

| Step | First-pass choice |
|---|---|
| File | `dl/ivtff/ZL3b-n.txt` |
| Section B | pages with `$L=B` in the page header |
| Running paragraph text | every locus whose type starts with `P` |
| Comments and marks | `<!...>`, `<%>`, `<$>` removed; `<->` and `<~>` end a word |
| Bracketed readings | `[a:b]` takes the first; `{...}` keeps its letters; `@nnn;` removed |
| Words | split at `.` and `,`; empty words dropped; words with `?` kept |
| Lines | one locus line is one line |
| Glyphs | `cth|ckh|cph|cfh|ch|sh|[a-z]`, after lowercasing |
| Common | a type counted 5 or more times in the text |
| Split one-off | a type counted once that cuts at a glyph boundary into two common types |
| Cut | largest product of the two counts, then leftmost |
| Order of cuts | first occurrence of the one-off type |
| MI | plug-in, bits |
| Excess | MI minus its mean over 200 shuffles of the second glyphs, fresh `Random(596)` per pair list, shuffled in place |
| E | all neighbor pairs in a line whose two words are both common |
| Bootstrap | 1,000 samples of the split one-offs, one `Random(5961)` per text, 20 shuffles per sample, SE with n - 1 |
| Join positions | neighbor positions (line, i) with both words common, in text order, `Random(5960).shuffle`, joined in that order if neither word is used, until `round(dose * positions)` |
| Planted one-offs | split one-offs whose type is a joined string |
| Recompute | common words, split one-offs and E on each planted text |

## Tolerances

**Exact**: split one-offs of unplanted B (1,330), common neighbor positions (12,503), joins (250 and 625), the gate
outcome and the verdict.

**Draw-based**: the two runs match if `|recount - T596| <= 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed
digit`. Both runs draw once, so `SE_target = SE_own`, measured in the recount:

| Value | SE of one run |
|---|---|
| S, E | sd of the 200 shuffle MIs / sqrt(200) |
| D (unplanted) | sqrt(SE_S^2 + SE_E^2) |
| Bootstrap SE | sd * sqrt((m4 / sd^4 - 1) / (4 * 1000)) from the 1,000 samples |
| Planted counts, planted D, exploratory excess | sd over 200 other planting seeds (0 to 199), one draw of each |
| Shift / SE | sd of the shift over the same seeds, divided by the seed-5960 SE |
| Share whose chosen cut is the join | sqrt(p(1 - p) / joins that are one-offs), pooled form if p is 0 or 1 |

The planted rows use the larger of this spread and the shuffle SE. The draw counts (200 shuffles, 1,000 bootstrap
samples, one planting draw) are the report's; they are checked against the code after the counts are committed, and a
different count replaces them.

If a value depends on set or dict order in the reviewed code, it is run under hash seeds 0 to 4 and judged by the
spread.

## Deciding rows

Every number printed in F669:

| Row | T596 |
|---|---:|
| Unplanted split one-offs | 1,330 |
| Unplanted S, E, D, SE | .220, .286, -.066, .023 |
| 5% split one-offs, D, SE | 1,737, -.027, .022 |
| Planted one-offs only D, 2% and 5% | -.115, -.096 |
| Shift / SE, 2% and 5% | 0.5, 1.7 |
| Exploratory 5%: one-offs excess, E, other joins, their excess | .200, .287, 143, .613 |
| Gate at 5% (shift / SE >= 2) | fail |
| Verdict | control-failed |

Every other number in `t596.json` is compared and reported, and decides nothing.

The gate is read under the seed T596 names (5960). The share of the 200 other planting seeds that pass it is reported.

## Unstated steps

Where the report leaves a step open, the reviewed code's convention is taken after the first-pass counts are pushed.
Each is listed in `unstated.csv` with its effect, and the numbers are judged under it. If the logged values reproduce
only with the loader as it stood when T596 ran, they are judged under that loader, and the committed loader's values are
reported beside them.

## Decision rule (the issue's)

- **supported**: every deciding value matches, and the gate outcome and the verdict follow.
- **refuted**: a deciding row fails, shown with the concrete case.
- **undecided**: a check cannot run.

## Run

`python3.14 -I -B`, standard library only, one process at `nice -n 10`. Two runs, compared with `cmp`.
