# T1775: is the A and B difference at word ends? (issue #1381)

**Verdict: control-failed** under the rule in [plan.md](plan.md). German and Dutch differ less at
word ends than the largest scribe pair does, in all 200 draws. So the word-end share does not tell
two languages from two scribes. A and B were not compared, and no E_end of A or B was computed.

E_end is the share of a comparison's JS carried by glyph pairs that end a word.

![E_end of every control comparison](t1775.svg)

## Deciding values

Draws are out of 200. ZL and IT are the runs at each transcription's size.

| Check | ZL | IT | Bar | Result |
|---|---:|---:|---:|---|
| Qualifying writers (forecast, counts only) | 6 | 6 | at least 6 | pass |
| Latin-Italian above every writer pair | 200 | 200 | at least 195 | pass |
| Spanish-Portuguese above every writer pair | 200 | 200 | at least 195 | pass |
| German-Dutch above every writer pair | 0 | 0 | at least 195 | **fail** |
| One scribe split below every writer pair (not a gate) | 182 | 183 | at least 195 | fail |
| E_end(A, B) above the largest writer pair (supported) | not computed | not computed | at least 195 | |
| E_end(A, B) at or below it (refuted) | not computed | not computed | at least 195 | |

| Comparison (ZL size) | E_end median | 2.5% | 97.5% | E_start median | JS mean |
|---|---:|---:|---:|---:|---:|
| Latin, Italian | .409 | .397 | .422 | .051 | .166 |
| Spanish, Portuguese | .256 | .243 | .272 | .144 | .098 |
| Scribes 7, 2 (highest median) | .215 | .198 | .232 | .013 | .044 |
| German, Dutch | .101 | .093 | .110 | .090 | .155 |
| Scribes 9, 1 (lowest median) | .061 | .050 | .073 | .104 | .053 |
| Scribe 9 split in two | .042 | .024 | .071 | .042 | .006 |

All 15 writer pairs and the split are in [spread_control.csv](spread_control.csv).

## Reading

* Two languages need not differ at word ends. About four fifths of the German-Dutch JS sits in pairs
  that neither start nor end a word (from the medians above).
* Two scribes of one language can differ more at word ends than two languages do.
* German-Dutch has a large JS (.155, more than any scribe pair), so its low E_end is not a lack of
  difference.
* The share of pairs that end a word is .16 to .19 in every control text, so word length does not
  explain the gaps between comparisons ([spread_control.csv](spread_control.csv)).

## Readings beside the deciding one

At ZL's size, draws out of 200.

| Bible splitter | Latin-Italian | Spanish-Portuguese | German-Dutch |
|---|---:|---:|---:|
| T1768 `split()` (deciding, accents dropped) | 200 | 200 | 0 |
| T1765 `bible()` (accents kept) | 200 | **180** | 0 |
| T1768 `split()`, markup removed | 200 | 200 | 0 |

The verdict is the same under all three. Spanish-Portuguese passes only with accents dropped.

## Choices the issue left open

| Step | Computed | Other reading |
|---|---|---|
| IT2a's size | its own N (57,819 pairs; ZL 57,633), writers and draws | the controls read the same at ZL's N |
| Gate | all three language pairs at both N | ZL's N alone (also fails) |
| "Every qualifying writer pair's" | above the largest pair of the same draw | each pair alone, not computed |
| Bible extraction | every `<seg>`, as T1765 | markup removed (table above) |

## What the plan and the issue got wrong

* The issue takes T1765 to have split the Bibles with `bible_u`. It used `bible()` of
  `scripts/t1383_recount.py`, which keeps accents and does not cut at combining marks. Both readings
  are above.
* A loader fault in T1383, T1762 and T1765: tags inside a verse become words. 94 Dutch verses hold
  `<sup class="versenum">`, and 12 Italian matches hold an unclosed `<seg ...>`. No call here
  changes. Earlier calls were not rerun.
* The negative control missed its bar. One scribe split in two has a higher E_end than some scribe
  pair in 17 or 18 draws.
* Merging letter forms before or after lowercasing gives the same words (0 differ).

## Commands

From the worktree root, Python 3.14, `DL=~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `shasum -a 256 -c SHA256SUMS` in `DL/t1762_nuremberg` (4,887 files) | 0 |
| `nice -n 10 python3.14 -B -s -P scripts/t1775_run.py counts DL results/t1775` | 0 |
| `nice -n 10 python3.14 -B -s -P scripts/t1775_run.py control DL results/t1775` | 1 (gate) |
| `bash scripts/t1775_check.sh DL <scratch>` | 0 |
| `python3.14 -B -s -P scripts/t1775_graph.py results/t1775` | 0 |

The `voynich` stage was not run. The check reruns `counts` and `control` with `PYTHONHASHSEED=0` to
`4`. All output files are byte-identical under all five seeds, so the spread over seeds is zero.

## Data

Nuremberg Letterbooks, books 2 to 5, [doi:10.5281/zenodo.13881575](https://doi.org/10.5281/zenodo.13881575),
CC-BY 4.0. M. Mayr et al., *Sci Data* 12, 811 (2025),
[doi:10.1038/s41597-025-05144-z](https://doi.org/10.1038/s41597-025-05144-z). No corpus text is
committed.
