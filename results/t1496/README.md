# T1496: independent recount of T864 (#1099)

**Verdict: refuted under the filed rule, on one printed value.** T864 gives ZL3b B's h2 - h3 as -.037
(`results/t864/README.md:14`, `findings.csv:956`). It is -.036483, which prints as -.036, as T864's own
`curves.csv` (-0.0365) and `summary.csv:11` (-0.036) have it.

**The reading stands.** All four Voynich cells bottom at order 2, with and without the word space. All 76
Bible stretches bottom at order 3 or 4.

The likely cause of -.037 is a second rounding: 1.890 - 1.927, or -0.0365 rounded again. I cannot tell which.

## Checks

| source | checks | failed |
|---|---:|---:|
| `results/t864/curves.csv` | 1761 | 0 |
| `results/t864/summary.csv` | 72 | 0 |
| `results/t864/pilot_output.txt` | 104 | 0 |
| `results/t864/README.md` | 74 | 1 |
| `findings.csv` row F955 | 15 | 1 |

`checks.csv` lists every check with its file and line. Adding .001 to one h2 makes 4 checks fail.
Timm and Naibbe rows are taken as printed.

One slip in the plan: it calls the ten language rows of `pilot_output.txt` per-language medians. They are
one stretch (A size, start .25) of every second language, and they were checked as that.

## Recounted Voynich curves

| cell | h0 | h1 | h2 | h3 | h4 | h5 | h6 | min | h2 - h3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL3b A space | 3.914 | 2.350 | 2.160 | 2.265 | 2.484 | 2.777 | 3.081 | 2 | -.105 |
| IT2a A space | 3.916 | 2.349 | 2.150 | 2.253 | 2.479 | 2.776 | 3.083 | 2 | -.103 |
| ZL3b B space | 3.867 | 2.109 | 1.890 | 1.927 | 2.045 | 2.235 | 2.469 | 2 | -.036 |
| IT2a B space | 3.871 | 2.117 | 1.889 | 1.928 | 2.046 | 2.235 | 2.466 | 2 | -.039 |
| ZL3b A no space | 3.945 | 2.593 | 2.426 | 2.588 | 2.904 | 3.270 | 3.575 | 2 | -.162 |
| IT2a A no space | 3.940 | 2.596 | 2.421 | 2.585 | 2.913 | 3.280 | 3.584 | 2 | -.165 |
| ZL3b B no space | 3.874 | 2.328 | 2.153 | 2.222 | 2.405 | 2.671 | 2.952 | 2 | -.070 |
| IT2a B no space | 3.876 | 2.342 | 2.165 | 2.240 | 2.430 | 2.698 | 2.982 | 2 | -.074 |

The 152 Bible curves are in `run/bible.csv`.

## Unstated steps

The report and task rows leave these out. Each takes the reviewed code's convention (`t864_curves.py`,
`t859_surprisal.py`). "Effect" is the largest move of any h_n, in bits, when that step alone is changed
(`toggles.csv`). Apart from the stretch starts, no change tried here moves a minimizing order off 2
(Voynich) or off 3 and 4 (Bible).

| step | convention taken | effect of changing it |
|---|---|---|
| scored positions | order n counts from position n; every order is scored from position 6 | under .001 (five other start rules) |
| pages | `f<n>r/v` only, so ZL3b's fRos (37 words) is dropped | .0008; ZL3b B h2 - h3 would be -.036567 |
| `<->` and other tags | removed, joining the words on either side | as spaces: .095; Voynich h2 - h3 -.088 to -.033 |
| uncertain space `,` | splits words | joined: .037 |
| `{x}` | keeps x | deleted: .012 |
| `[a:b]` | takes a | takes b: .004 |
| word filter | a chunk counts only if all `a-z` (drops `?`, `@NNN;`, `'`) | keep the letters: .029 |
| stream | one per cell in file order; contexts cross lines and pages | a line-break symbol at line ends: .121 |
| alphabet size | distinct symbols in the stream; uniform base 1/V | not varied |
| Bible files | `dl/bible/*.xml` (commit 44e5fca1), verse text, lowercased runs of letters | not varied; all 152 word and glyph counts match |
| Bible markup inside a verse | read as words (Dutch, Italian; see F970) | stripped: .0035 |
| Latin spelling | j to i, v to u | kept: .074 |
| 19 languages | T848's list | not varied |
| stretch starts | .05, .25, .45, .65, .85 of the word list; T864 takes the 2nd and 4th | the other three: see below |
| group summaries | `summary.csv` takes medians of 4-decimal values | unrounded: the 4-cell no-space median h3 prints 2.413, not 2.412 |

## The stretches T864 did not use

T864's 76 texts are two of five stretch starts per language and size. I also counted the other 114
(`stretch024/`, exploratory, not part of the verdict).

| word space | order 2 | order 3 | order 4 | order 5 |
|---|---:|---:|---:|---:|
| with | 0 | 16 | 97 | 1 |
| without | 1 | 73 | 39 | 1 |

The one natural text at order 2 is Croatian at start .45, A size, without the space (h2 - h3 -.021).

## Loader

`t859_surprisal.py` has one commit (6d577a5e), before T864 and unchanged since. The committed loader is the
logged one.

## How independent

- The recount is my own standard-library code. No `t864` or `t848` script or import was run or imported.
- Voynich counts were blind: pushed at 1bbcb3c3 before any script or `curves.csv` was opened. All 8 orders
  were 2. Six of the pilot's 14 A values were off by .001, from the start rule.
- **Bible counts were not blind.** The `t848_brevity.py` docstring, the one part allowed, does not say how
  the stretches are cut, so the cut and tokenizer come from `t859_surprisal.py`.
- Seen before the blind pass: rows F949 and T855 (T848's parser drops `<->` and fRos), F955's note that the
  loader joins at drawing marks, and my memory notes on T790's word reading.
- Read after it: the closing comment of #467.
- T864 imports none of the earlier code I had read (t063, t054, t045, t184_192, t193_200).

## Margins and run

- The closest recounted value to a 4-decimal rounding edge is 7e-10 away, far above double-precision error.
- The smallest gap between the two lowest h_n of any text is .00047 bits.
- ZL3b B's h2 - h3 is .000017 from the -.0365 edge.
- Python 3.10.0, standard library, one process at below-normal priority. Two runs are byte-identical.

```sh
python3 -I -B scripts/t1496_recount.py DL results/t1496/run
python3 -I -B scripts/t1496_compare.py . results/t1496/run
python3 -I -B scripts/t1496_toggles.py . DL results/t1496/run results/t1496/toggles.csv
```
