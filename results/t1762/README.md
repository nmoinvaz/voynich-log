# T1762: A and B against two scribes of one chancery (issue #1368)

**Verdict: supported** under the rule in [plan.md](plan.md). A and B differ more, on R, than any two of
six Nuremberg council scribes, in 199 of 200 draws (bar 195).

**The verdict rests on the denominator of R.** As written, one scribe pair is farther apart than A
and B in raw JS (.114 against .095). This was looked at after the verdict and decides nothing.

R is the JS of glyph pairs between two groups, divided by the mean JS between the halves of each.

![R and raw JS of every comparison](t1762.svg)

## Deciding values

| Check | Value | Bar | Result |
|---|---:|---:|---|
| Qualifying writers (forecast, counts only) | 6 | at least 4 | pass |
| Positive control: Latin-Italian R above the largest writer pair | 200/200 | at least 195 | pass |
| Negative control: one scribe split, below the largest writer pair | 200/200 | at least 195 | pass |
| R_AB above the largest writer pair (supported) | 199/200 | at least 195 | met |
| R_AB below the largest writer pair (refuted) | 1/200 | at least 100 | not met |

| R over 200 draws | Median | 2.5% | 97.5% |
|---|---:|---:|---:|
| Currier A, B | 13.33 | 10.54 | 15.71 |
| Latin, Italian | 21.62 | 18.87 | 26.23 |
| Scribes 9, 6 (highest median) | 9.42 | 8.16 | 10.56 |
| Scribes 1, 8 (lowest median) | 2.18 | 1.83 | 2.52 |
| Scribe 9 split in two | 0.55 | 0.44 | 0.68 |

The largest writer-pair R of a draw has median 9.50 and runs from 7.96 to 11.18.

## Groups

N is 57,633 glyph pairs, ZL3b's A (B holds 129,175).

| Writer ID | Pages | Words | Glyph pairs | Qualifies |
|---|---:|---:|---:|---|
| 9 | 717 | 167,272 | 922,354 | yes |
| 1 | 758 | 121,062 | 701,920 | yes |
| 7 | 424 | 79,297 | 442,721 | yes |
| 2 | 116 | 18,230 | 105,786 | yes |
| 8 | 97 | 17,656 | 101,578 | yes |
| 6 | 108 | 12,851 | 74,779 | yes |
| 10, 11, 12, 13 | 21 | 2,848 | 16,747 | no |

## Not deciding

| Set | R_AB | Largest writer pair R (median) | Draws R_AB above it |
|---|---:|---:|---:|
| Deciding | 13.33 | 9.50 | 199/200 |
| Herbal A, herbal B (N = 18,552) | 6.82 | 3.95 | 200/200 |
| Letter forms merged | 13.33 | 5.98 | 200/200 |

JS values beside T181's. T181 split random words; here the halves are alternate pages.

| JS (mean over draws) | Here | T181 |
|---|---:|---:|
| A, B | .0952 | .0942 |
| A halves | .0066 | .0054 |
| B halves | .0078 | .0049 |
| Latin, Italian | .1746 | .1788 |

## After the verdict

Chosen after R was read ([t1762_posthoc.py](../../scripts/t1762_posthoc.py)). None of it changes the
verdict, and all of it limits what the verdict says.

| Raw JS, mean over draws | A, B | Largest writer pair | Draws A, B above it |
|---|---:|---:|---:|
| As written | .0952 | .1141 | 0/200 |
| Letter forms merged | .0952 | .0645 | 200/200 |

* **Halves.** Voynich halves differ by .0066 and .0078, scribe halves by .0112 to .0136. A scribe
  sample holds 642 to 718 distinct glyph pairs, A 372 and B 339. More distinct pairs should mean more
  sampling noise in the halves, and so a lower R for German. That link was not tested.
* **Letter forms.** The five widest scribe pairs all hold scribe 9. Scribe 9 writes `ı` for 82% of
  i, the other five for 7% to 30%. Merging the forms lowers scribe 9's pairs from R 7.1-9.4 to
  4.8-5.8. These files cannot tell a scribe's habit from a transcriber's. Scribe 9 writes only in
  books 4 and 5.
* With forms merged, R and raw JS agree that A and B are farther apart than any scribe pair.

## Limits

* One chancery, German, six scribes. The alphabet and its size differ from the manuscript's.
* Writer IDs are taken to name one person across the four books.
* A is used whole, so only B and the scribes vary between draws.
* A scribe's sample spans up to four books and years; topic and date are not held fixed.

## Choices the issue left open

The plan fixed these before any JS. Only the first reading of each was computed.

| Step | Computed | Other reading |
|---|---|---|
| Size N | glyph pairs | A's word count |
| Nested `<expan>` (19 of 119,031) | one mark for the outermost | one mark each |
| Negative control | added, as a gate | the issue names none |

No value showed the plan to be wrong.

## Commands

From the worktree root, Python 3.14, `DL=~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `shasum -a 256 -c SHA256SUMS` in `DL/t1762_nuremberg` (4,887 files) | 0 |
| `nice -n 10 python3.14 -B -s -P scripts/t1762_run.py control DL results/t1762` | 0 |
| `nice -n 10 python3.14 -B -s -P scripts/t1762_run.py writers DL results/t1762` | 0 |
| `nice -n 10 python3.14 -B -s -P scripts/t1762_run.py voynich DL results/t1762` | 0 |
| `nice -n 10 python3.14 -B -s -P scripts/t1762_posthoc.py DL results/t1762` | 0 |
| `bash scripts/t1762_check.sh DL <scratch>` | 0 |
| `python3.14 -B -s -P scripts/t1762_graph.py results/t1762` | 0 |

The check reruns every stage with `PYTHONHASHSEED=0` to `4`. All 12 output files are byte-identical
under all five seeds (60 of 60 `cmp`).

## Data

Nuremberg Letterbooks, books 2 to 5, [doi:10.5281/zenodo.13881575](https://doi.org/10.5281/zenodo.13881575),
CC-BY 4.0. M. Mayr et al., *Sci Data* 12, 811 (2025),
[doi:10.1038/s41597-025-05144-z](https://doi.org/10.1038/s41597-025-05144-z). No corpus text is
committed.
