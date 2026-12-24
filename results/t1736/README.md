# T1736: do medieval scribes lean by page, with each page's twins pooled into one cell?

**Verdict: supported.** All 6 qualifying manuscripts have pages that lean more than chance between a
word's abbreviated and full form. The bar was at least half. A page lean in abbreviation is found in
ordinary scribal work. All 6 are Middle Dutch from one project (Herne), so this says nothing about Latin
or German scribes. Rule and choices: [plan.md](plan.md).

![Mean z squared per manuscript against its null](t1736.svg)

## Deciding values

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Manuscripts that pass the forecast | 6 | at least 5 | decidable |
| Positive control (H1) | 20 of 20 | 18 of 20 | passed |
| Qualifying manuscripts above their null q99 | 6 of 6 | at least 3 | **supported** |

| ID | Pages | Power of 1,000 (bar 970) | Mean `z^2` | Null q99 (bar) | p |
|---|---:|---:|---:|---:|---:|
| H1 | 121 | 1,000 | 87.24 | 1.34 | .0001 |
| H4 | 90 | 980 | 1.47 | 1.37 | .0024 |
| H5 | 82 | 1,000 | 11.51 | 1.39 | .0001 |
| H11 | 104 | 1,000 | 4.89 | 1.36 | .0001 |
| H12 | 362 | 1,000 | 2.42 | 1.18 | .0001 |
| H13 | 184 | 1,000 | 7.71 | 1.25 | .0001 |

H3, H8 and H9 have page cells but fail the forecast (18, 173 and 67 of 1,000). The other 29
manuscripts have no cell. H4 is the closest call, both on power and on its score.

## Not deciding

Mean `z^2`, with each reading's own null q99 in brackets. "none" means no page reaches `V` of 2.

| ID | Twin by line fifth (T1731's strata) | Scribe and work held | Ground-truth pages only | Machine-read pages only | Ground-truth token share |
|---|---:|---:|---:|---:|---:|
| H1 | 85.26 (1.31) | 2.93 (1.33) | 44.48 (2.07) | 90.66 (1.35) | 11% |
| H4 | 1.44 (1.39) | 1.47 (1.37) | 1.47 (1.37) | none | 100% |
| H5 | 10.89 (1.39) | 4.32 (1.40) | 11.51 (1.39) | none | 100% |
| H11 | 4.62 (1.34) | 4.71 (1.35) | none | 4.86 (1.34) | 0.8% |
| H12 | 2.36 (1.18) | 2.42 (1.18) | none | 2.42 (1.18) | 0.2% |
| H13 | 7.21 (1.25) | 6.13 (1.25) | 0.65 (4.02) | 7.88 (1.26) | 3% |

* **Strata.** T1731's strata give the same 6 of 6. The choice between the two does not matter here.
* **Scribe and work.** All 6 stay above their null with both held. H1 falls from 87.24 to 2.93 and H5
  from 11.51 to 4.32, so most of their spread lies between scribes or works, not between pages of one.
  The deciding value counts that spread, as the rule fixed. H1 has 2 scribe and work groups, H5 3,
  H11 3 and H13 2 (`t1736_groups.py`). H4 and H12 have 1, so their two columns barely differ.
* **Transcription.** H4 and H5 are hand-made throughout and both pass, so the result does not rest on
  machine reading alone. H13's 3 ground-truth pages are too few to show anything.
* **The Voynich.** T1663's IT2a mean `z^2` is 3.54. Its cells are a page and a glyph pair and its page
  sizes differ, so the sizes do not compare (T1651).

## What this does not show

* H1, H11, H12 and H13 are mostly machine readings, which may drop abbreviation marks on faint pages.
* A page lean is not told apart from a lean that runs over several pages, or one that lasts a few lines.
* The Herne expansions are not hand-checked.

## Notes on the plan and the brief

* The assignment message said only the cell and the seed change from T1731. The issue says labels are
  permuted within each twin, where T1731 used twin by line fifth. The issue's wording decided, the
  coordinator agreed while the counts step ran, before the forecast. Both readings are above.
* T1731's report said its 6 pooled-cell candidates were mostly machine readings. H4 and H5 are not.
* No bar was changed.

## Commands

From the repository root, Python 3.14 standard library, `nice -n 10`, at most 2 processes. `<dl>` is
`~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1736.py check` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1736_run.sh counts <dl> results/t1736 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1736_run.sh forecast <dl> results/t1736 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1736_run.sh control <dl> results/t1736 <scratch>` | 0 |
| `PYTHONHASHSEED=0 sh scripts/t1736_run.sh score <dl> results/t1736 <scratch>` | 0 |
| `python3.14 -B -s scripts/t1736_plot.py` | 0 |
| `python3.14 -B -s scripts/t1736_groups.py <dl>` | 0 |
| `sh scripts/t1736_repeat.sh <dl> <scratch>` | 0 |

The repeat makes `counts.json`, `order.json`, `forecast.json`, `control.json` and `score.json` again
under `PYTHONHASHSEED=1`. All five are byte-identical. No value depends on set order. The loader checked
every hash in T1616's `SHA256SUMS` on each run.
