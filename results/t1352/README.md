# T1352: recount of T204 (issue #955)

## Verdict: supported

Under the reviewed code's convention on the open steps, every paragraph count and JS value
matches exactly and every null mean within tolerance, for the T204 table and F206. Every call
follows.

One reading fails, and it is stated here so it can be overruled. The plan fixed my own null seeds.
On my seed the Latin p is 1.000 against .990. The planned tolerance takes SE from own p, so at
p = 1 it has zero width (`results/t201_205.md:39`, `:40`, `findings.csv:207`).

| Latin p | Draws | Draws at or above observed | p |
|---|---:|---:|---:|
| T204 | 200 | 198 | .990 |
| own seed | 200 | 200 | 1.000 |
| reviewed seed 4 | 200 | 198 | .990 |
| own seed, long run | 5,000 | 4,986 | .997 |

The null seed is a step T204 leaves open, so the code's seed decides, and it gives .990 exactly.
The long run puts two misses in 200 within chance. The call (p >= .05) holds on every seed tried.
`checks.csv` keeps both: 53 of 56 pass, and the three failures are the own-seed rows above.

## Numbers

| Row | Paragraphs | JS | Null mean, as ruled | Null mean, size-matched | p |
|---|---:|---:|---:|---:|---:|
| Latin | 1,499 | .0009 | .0012 | .0012 | see above |
| Latin, Apicius first lines | 1,499 | .0597 | .0012 | .0012 | .005 |
| Voynich A | 232 | .0285 | .0091 | .0101 | .005 |
| Voynich B | 417 | .0198 | .0055 | .0060 | .005 |

The report's side claim holds: first lines keep fewer words (A 6.19 against 6.93 per later line,
B 7.63 against 9.10).

## Unstated steps

`unstated.csv` lists each one with the effect of my first choice. The large ones:

| Step | Reviewed code | My first pass | JS with my choice |
|---|---|---|---|
| Glyph | ch, sh and benched gallows are one glyph | each EVA letter | A .0224, B .0175 |
| Odd words | dropped unless all a-z | kept | A .0331, B .0208 |
| Latin paragraphs | first 60,000 Vulgate words, 5 lines of 8 | one per chapter | Latin .0117 |
| Apicius text | unnumbered `<p>` of 6+ words | all page text | Apicius .0567 |

The first pass is in `counts_first.json`.

## Caveat on the negative control

Not part of the verdict. T204's Latin paragraphs are arbitrary 40-word blocks, so their first
lines have no reason to differ. With Vulgate chapters as paragraphs (my first pass), Latin first
lines do differ: JS .0117, null mean .0015, p .005 over 1,189 chapters. The control shows the
statistic is quiet on arbitrary blocks. It does not show that real paragraph openings in a
language stay quiet, so F206's "display register" may be what text openings do in general.

## Parse note

`scripts/t130_133.py:19` removes `<~>` as a comment, which joins the words on both sides. Six
paragraph lines in ZL3b have it. JS does not move at 4 decimals. No text slip found in T204's
report section, task row or finding.

## Independence

`plan.md` (041e2fc5) and the first-pass counts (e0af0ed4) were pushed before any T204 code was
read. Before that I read the issue, lines 33 to 46 of `results/t201_205.md`, T204's task row and
F206, plus data files. I opened no T204 log and have no memory of its code. Afterwards I read
`t201_205.py` and the parse helpers it imports. The recount scripts import none of them.

The issue names surface-laptop-4 and Python 3.10. The run was reassigned to the Mac mini, Python
3.14.

## Commands

All from the repository root, as `nice -n 10 python3.14 -I -B`.

| Command | Exit |
|---|---:|
| `scripts/t1352_recount.py <scratch> --draws 2` (timing step) | 1, then 0 |
| `scripts/t1352_recount.py results/t1352/counts_first.json` | 0 |
| `scripts/t1352_reviewed.py results/t1352` | 0 |
| `scripts/t1352_reviewed.py <scratch>` | 0 |
| `scripts/t1352_latin_p.py results/t1352/latin_p.json` | 0 |

The exit 1 was a divide by zero in my script, on a word length drawn entirely into the first-line
set. It was fixed before any 200-draw run. `cmp` of the two reviewed runs (`counts.json`,
`checks.csv`, `unstated.csv`) and of a rerun of the first pass all exit 0. The long diagnostic ran
once.
