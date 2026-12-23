# T1003 plan: independent recount of T974's curvature (#606)

Written before any count. T974's scripts and CSV files have not been opened. Sources so far:
`results/t974/plan.md`, `README.md`, the rule and comments on #577, the T652 reader
(`scripts/t652_sources.py`, `t641_ordinary.py`) and the first lines of the data files.

## Steps
1. Phase 1: `scripts/t1003_recount.py` counts under the choices below. Commit its output.
2. Then read `scripts/t974_zipfshape.py` (and the T848 parse it names).
3. Phase 2: where an unstated step differs, rerun under T974's convention. The verdict is judged
   on phase 2. A step the plan does state but the code does differently is a finding, not a
   convention to copy.
4. Two runs, byte-identical.

## What is recounted
* Tokens, types and rank-frequency list for ZL3b-A, ZL3b-B, IT2a-A, IT2a-B.
* C for the four cells.
* C for the French Bible, Dutch Bible and H1, each cut to each cell's token count.

## Stated by T974
C = slope(11,300) - slope(1,10), least squares of log frequency on log rank, types sorted by count.
Running text, A and B by page language, P lines, plain a-z words, first bracket alternative,
drawing marks and labels excluded. Natural stretch: N tokens from floor(.45 (length - N)).
Natural tokens: XML tags stripped, lowercased, runs of letters; medieval words are the reader's
tokens lowercased.

## Unstated steps, phase 1 choice
| step | choice |
|---|---|
| P lines | any locus whose type starts with P (P0, Pb, Pc, Pt) |
| page language | `$L=` in the page header; pages without it are dropped |
| separators | `.` and `,` both split words |
| `<->`, `<~>` | split words |
| `<%>`, `<$>`, `<!...>` | removed without splitting |
| `{...}` | braces removed, letters kept |
| non-plain word | a word holding `?`, `@nnn;`, `'` or a capital is dropped whole |
| log base | natural (no effect on a slope) |
| rank ties | no effect on C, since only sorted counts enter |
| Bible text | the whole file, header included, tags replaced by spaces, entities decoded |
| letters | Unicode `isalpha` runs, no normalization |
| H1 tokens | T652 `herne` rows, before the reader drops continuation words |

## Verdict
* supported: all 8 token and type counts exact and every C matches to 3 decimals.
* refuted: any one fails under phase 2, shown as a concrete case.
* undecided: a check cannot run.

A C matches when it differs from T974's stored value by less than .0005. Cell values and the
natural minima are compared with `README.md`. Dutch and H1 are printed there to 2 decimals only,
so their full values come from T974's `natural_<cell>.csv`, opened after phase 1.
