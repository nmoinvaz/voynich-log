# T1324: recount of T355 (vertical first-glyph repeat, position held)

**Verdict: supported.** Under T355's code conventions all 29 deciding rows and the 63 other table
values match. The ten pair counts match exactly, and both calls follow: ZL refuted, IT2a undecided.
No failing case. The 3 SE tolerance, reported beside the deciding rule, also passes everywhere.

## Deciding values

| value | T355 | recount | draw-free |
|---|---:|---:|---:|
| ZL first glyph O/E, d = -2 | 1.01 | 1.009 | 1.010 |
| ZL first glyph O/E, d = 0 | 1.03 | 1.030 | 1.029 |
| ZL first glyph O/E, d = +2 | 1.05 | 1.047 | 1.047 |
| ZL z, d = 0 | 2.1 | 2.05 | 2.10 |
| ZL half 1 z, d = 0 | 2.0 | 1.96 | 1.93 |
| ZL half 2 z, d = 0 | 1.0 | 1.07 | 1.04 |
| ZL whole word O/E, d = -2 | 1.05 | 1.053 | 1.052 |
| ZL whole word O/E, d = -1 | 0.73 | 0.735 | 0.735 |
| ZL whole word O/E, d = 0 | 0.52 | 0.523 | 0.522 |
| ZL whole word O/E, d = +1 | 0.48 | 0.474 | 0.475 |
| ZL whole word O/E, d = +2 | 0.68 | 0.685 | 0.685 |
| ZL whole word z, d = 0 | -10.4 | -10.56 | -10.66 |
| IT2a first glyph O/E, d = 0 | 1.03 | 1.036 | 1.036 |
| IT2a z, d = 0 | 2.4 | 2.60 | 2.54 |
| IT2a half 1 z, d = 0 | 2.1 | 2.11 | 2.05 |
| IT2a whole word O/E, d = 0 | 0.51 | 0.510 | 0.509 |
| IT2a whole word z, d = 0 | -11.0 | -11.06 | -10.90 |

"Draw-free" uses the exact mean and variance of the same null, with no permutations.

ZL's "refuted" is close to its bar. It needs both half z's under 2, and half 1 is 1.93 draw-free. A
new 1,000-permutation run would reach 2 and read "undecided" about 8% of the time (normal
approximation, sd 0.054).

## Unstated steps

The report and task row leave these open. The first pass used my reading, the verdict uses the
code's. "Fail" counts the deciding rows that fail when that one step goes back to my reading.
unstated.csv also gives each step's effect on n, z and the calls.

| step | T355's code | my plan | fail |
|---|---|---|---:|
| pages kept | only `$L=A` or `B` | every page | 16 |
| page names | `f<number><r or v>`, so fRos is left out | every page | 7 |
| unreadable words | dropped, gap closed | kept for places, never paired | 13 |
| gap line | `<->` needs a readable word on both sides | any `<->` | 0 |
| `<~>` | removed, joins words | gap line | 0 |
| line adjacency | other loci skipped over | other loci break the pair | 10 |
| paragraph start | `<%>` or an `@` locus | `<%>` only | 10 |
| glyph unit | ch, sh, cth, ckh, cph, cfh are one | EVA letters | 16 |
| start past the upper line | last upper word | no pair | 7 |
| fifth of the line | from the start place | from the word index | 6 |
| page halves | sorted pages, shuffled, alternate | file order, shuffled, first half | 3 |
| null sd | n divisor | n - 1 divisor | 0 |

One more is not switched: T355 keeps one `Random(355)` stream for the page split and then the
permutations. My draws are my own (seed 1324), which the tolerance covers.

The first pass missed all ten counts (ZL d = 0: 19,695 against 19,984). With every step reverted,
the judge script gives the first pass's n and observed matches in all 40 cells.

## Text slips

1. `findings.csv:352` (F351): "no higher than two words away (1.05)" holds for d = +2 only. d = -2
   is 1.01 (`results/t355_ZL3b-n.md:7`), below d = 0.
2. `results/t355_ZL3b-n.md:9` prints half 1 z as 2.0 under a "refuted" verdict (`:14`) that needs
   z < 2. The unrounded value is under 2; one decimal hides it.

## Independence

- Before the first-pass counts were pushed (fd866998) I read only the two T355 reports, its
  tasks.csv row, F351 and issue #927.
- I had a memory note from the T348 recount (#913) that scripts built on
  `t328_gap_junction.lines` keep only `$L=A/B` pages and drop words outside a-z. The plan says so,
  and the first pass did not use it.
- After the push I read `t355_vertical_repeat.py`, `t328_gap_junction.py`,
  `t348_vertical_avoid.py` and the tokenizer in `song_check.py`. Nothing of theirs is imported.
- F351 cites F353 (T357) as a correction. I did not open it. This recount says only that T355's
  numbers follow from its stated rule and code, not that its null was the right one.

## Commands

Run from the repository root. Data: `~/Source/voynich-log/dl/ivtff`, sha256 in `first/counts.json`.
T355's reports name `voynich_20261028/data/`, which is not in the repository; the exact counts are
the evidence that the text is the same.

| command | exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1324_count.py results/t1324/first 1000` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1324_judge.py results/t1324` | 0 |

The first command ran twice with identical `counts.json`. The second ran twice with identical
`checks.csv`, `judged.json`, `unstated.csv` and `judge.log` (its stdout). The judge script reads
`first/counts.json` from its target folder, so copy it there for a rerun elsewhere.

One earlier judge run exited 1 on its check against the first pass. With unreadable words kept,
`lower()` broke the gap marker. The judged values never took that path; the step's effect row did.
It is fixed.

## Runner

The issue names surface-laptop-4 and Python 3.10. This ran on the Mac mini with python3.14, standard
library only, one process.
