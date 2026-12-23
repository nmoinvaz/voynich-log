# T1630: does the scribe squeeze text into a page's last lines?

**Verdict: refuted.** On the 23 IT2a Currier B recipe pages the last 3 full lines carry 3.72 glyphs *fewer* than the page's other full lines (D = -3.7175, one-sided p = 1.0000). The page-end squeeze predicts the opposite sign. The positive control passed first (planted 8%: 20 of 20 draws p < .01; unplanted: 0 of 20).

Plan: `plan.md` (sha256 29b76872989f710dc9cd9673f27dc2550c3e4ae0dbd593de77dec74fcba0f629), written before any glyph count per line. Kept as written.

## Deciding values against the bars

| value | observed | bar | result |
| --- | --- | --- | --- |
| eligible IT2a decision pages ($L=B, $I=S, >= 6 full lines) | 23 pages, 794 full lines | >= 15 | met |
| planted copy p < .01 | 20 of 20 draws | >= 18 of 20 | pass |
| unplanted copy p < .01 | 0 of 20 draws | <= 1 of 20 | pass |
| D, last 3 minus other full lines, glyphs per line | -3.7175 | > 0 | fails |
| one-sided p (10,000 shuffles, seed 1630) | 1.0000 (lower tail 0.0001) | < .01 supported; > .05 refuted | refuted |

19 of the 23 pages have D < 0 (`pages.tsv`).

## Beside the verdict (not deciding)

D = mean of the first or last 3 full lines minus the page's other full lines, averaged over pages. Null sd is about 0.54 glyphs (0.15 words) for 23 pages.

| source, set | pages | last 3 glyphs | first 3 glyphs | last 3 glyph units | last 3 words | first 3 words |
| --- | --- | --- | --- | --- | --- | --- |
| IT2a recipe (deciding) | 23 | -3.72 (p_hi 1.000) | +2.35 (p_hi .0001) | -2.75 | -0.42 | +0.34 (p_hi .013) |
| IT2a all other, >= 10 paragraph lines | 102 | -4.37 | +4.59 | -3.67 | -0.62 | +0.75 |
| ZL3b recipe (exploratory) | 23 | -3.66 | +2.34 | -2.70 | -0.34 | +0.20 |
| ZL3b all other (exploratory) | 106 | -3.93 | +4.39 | -3.27 | -0.61 | +0.69 |

Every set gives the same sign. Lines shorten down the page: the first full lines are long and the last are short, in glyphs and in words. All p values are in `scores.tsv`.

Exploratory (`profile_exploratory.tsv`, run after the verdict): mean glyph deviation from the page mean, IT2a recipe pages, falls from +2.3 at lines 2-3 to -3.4 at the last three full lines. It tapers smoothly over the page. It does not come from the lines just before a paragraph's last line (those sit at -0.5 to +0.4). The smooth fall fits a text block that narrows or a hand that writes larger toward the foot. This test cannot tell which.

## Calibration (CREMMA Latin, descriptive only)

115 pages from 21 manuscript folders, MainZone DefaultLines, same statistic. Last 3 full lines minus the rest: **+1.25 glyphs** (p_hi .0001), +0.40 words. The first 3: -0.25. Per manuscript it varies from -2.6 to +6.2 glyphs, mostly on 4 to 6 pages each (`calib_cremma.tsv`). Latin scribes tend to write slightly more on the last lines of a page, and the Voynich pages show the opposite. No verdict is drawn from this.

## Commands and exit codes

Run from the worktree root, `nice -n 10`, `DL` is the data folder `dl`. Each took one process.

| command | exit | time |
| --- | --- | --- |
| `python3 -I -B scripts/t1630.py eligible dl results/t1630` | 0 | 0.2 s |
| `python3 -I -B scripts/t1630.py control dl results/t1630` | 0 | 107 s |
| `python3 -I -B scripts/t1630.py score dl results/t1630` | 0 | 20 s |
| `python3 -I -B scripts/t1630.py calib dl results/t1630` | 0 | 42 s |
| `python3 -I -B scripts/t1630.py profile dl results/t1630` | 0 | 6 s |

Order: `eligible` (line counts only, wrote `eligible_*.csv`), then `control`, then `score`. `score` exits 3 without a passing `control.txt`. `verdict.txt` records the sha256 of plan.md and control.txt that it used.

Reproducibility: the full pipeline (all five stages) was run again into separate folders with PYTHONHASHSEED 0, 1, 2, 3 and 4. All 10 output files are byte-identical (`cmp`) to the first run, which used the default random hash seed. There is no spread.

## Reading choices (from plan.md)

IT2a: `<...>` removed, words split at `.`, glyph = each letter a-z and `?`. ZL3b: `[a:b]` takes `a`, braces are dropped, `,` splits words. Paragraph last line = line holding `<$>`. Gap = a line holding `<->` or `<~>`. Glyph units (ch sh cth ckh cph cfh as one) are secondary.

## What the plan got wrong or left open

- The plan listed four stages. A fifth, `profile`, was added after the verdict and is labeled exploratory. Control and score code did not change after their runs, and the final script reproduces both outputs byte for byte.
- The CREMMA folder was not on the machine. It was downloaded (`sources.md`) after the verdict-bearing stages were planned; it does not enter the verdict.
- The rule's "squeeze" has a clear competitor that the data now shows: a systematic taper of line length over the page. Because the null shuffles lines within a page, this test is blind to why the taper exists.
- The dependency T1610 was not checked.
- The eligible-page list was not committed to git before counting (no commit rights here); order is shown by the stage design and by the hashes in `verdict.txt`.

## Files

`plan.md`, `eligible_it2a.csv`, `eligible_zl3b.csv`, `eligible_summary.txt`, `control.txt`, `scores.tsv`, `pages.tsv`, `lines.tsv`, `verdict.txt`, `calib_cremma.tsv`, `profile_exploratory.tsv`, `sources.md`, `sources_sha256.txt`; script `scripts/t1630.py`.
