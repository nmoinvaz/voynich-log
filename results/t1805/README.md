# T1805: alignment of the recipe section against two alphabetical pharmacopoeias (build)

**control-failed.** A clean planted copy of a book is found at p <= .01 in 4/20 sections (Antidotarium) and 10/20
(Circa instans), against a bar of 18/20. No level of abridgment reaches the usable bar of 16/20. No manuscript
paragraph was aligned to a book.

## Deciding values

| value | Antidotarium | Circa instans | bar | verdict |
|---|---:|---:|---|---|
| clean plant found | 4/20 | 10/20 | >= 18 | fails |
| fillers found | 0/20 | 0/20 | <= 1 | passes |
| worse drift competitor found | 0/20 | 1/20 | <= 1 | passes |
| best forecast level found | 1/20 | 3/20 | >= 16 | not reached |

The full forecast is in [../t1805_forecast.md](../t1805_forecast.md).

![plants found by entries kept](found.svg)

## Why it fails (post hoc, not in the plan)

`diag_clean.csv`: the head table counted from the true pairs was given to the same aligner on the 40 clean plants.

| clean plants | Antidotarium | Circa instans |
|---|---:|---:|
| plants where that table scores above the search's best | 20/20 | 16/20 |
| entries matched to their own paragraph, search | 668/2760 (24%) | 1524/4100 (37%) |
| entries matched to their own paragraph, true table | 2621/2760 (95%) | 3883/4100 (95%) |

The score mostly holds the right alignment; the search for the head table does not reach it. This table is counted
from the answer, so it does not show that a better search would pass the null: a free table may fit permuted books as
well once searched equally hard. That is the thing to test next, on plants.

## What was built

- `scripts/t1805_books.py`: ordered entry lists, `entries_antidotarium.csv` (138) and `entries_circa.csv` (205).
  Editions and hashes in `SOURCES.md`.
- `scripts/t1805_align.py`: score, plants, block-permutation null and arms, as in `plan.md`.
- Chosen on seeds 0 to 7 (`dev.csv`): r .5, a 20, b 0. The mean z there was already low (Antidotarium .25,
  Circa instans 1.54).

## Commands

| command (from the repository root) | exit |
|---|---:|
| `python3.14 -B -s scripts/t1805_books.py ~/Source/voynich-log/dl/t1805_books results/t1805` | 0 |
| `python3.14 -B -s scripts/t1805_align.py dev ~/Source/voynich-research` | 0 |
| `python3.14 -B -s scripts/t1805_align.py control ~/Source/voynich-research` | 0 |
| `python3.14 -B -s scripts/t1805_align.py run ~/Source/voynich-research` | 0 |
| `python3.14 -B -s scripts/t1805_diag.py ~/Source/voynich-research` | 0 |
| `python3.14 -B -s scripts/t1805_graph.py` | 0 |
| `sh scripts/t1805_rerun.sh ~/Source/voynich-research <scratch>` | 0 |

All ran under nice 10 with at most 2 worker processes.

The repeat run (`PYTHONHASHSEED=1`: dev, control, forecast, diagnostic, graph) gave byte-identical CSV and SVG
outputs. The first run used Python's default random hash seed.

## Where the plan falls short

- The Antidotarium has 138 recipes against 292 paragraphs, so it can fill less than half the section. The issue's
  reading, that the section is one book, cannot hold for it alone.
- The Circa instans list has 205 chapters. The book has more, so some chapters are joined, and it is the Old French
  text; the Latin print's headings were badly read.
- Planted lengths follow the book's spread and filler lengths the section's. A clean plant's length ranks are
  therefore not exact.
- The setting was chosen at k = .75, where there was little signal to choose by.
- Only the ZL3b layout was used.
