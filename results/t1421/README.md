# T1421: independent recount of T342 (near-repeats and the vocabulary's edit shape)

## Verdict: supported

Under T342's conventions every Voynich value in `results/t342.md` and F341 reproduces. All counts,
shares, background shares and differences match to the printed decimal. All six interval ends are
within tolerance. The call is the same: refuted as copy and adapt. 22 deciding rows, 0 failures
(`checks.csv`).

| Text | Local near-repeats | First glyph, % | Last glyph, % | Background end share, % | Difference (95% interval), points |
|---|---:|---:|---:|---:|---|
| A, T342 | 1146 | 53.5 | 20.9 | 77.7 | -3.3 (-5.8 to -0.9) |
| A, recount | 1146 | 53.5 | 20.9 | 77.7 | -3.3 (-5.8 to -0.8) |
| B, T342 | 2197 | 44.9 | 12.5 | 55.3 | +2.1 (+0.1 to +4.1) |
| B, recount | 2197 | 44.9 | 12.5 | 55.3 | +2.1 (-0.0 to +4.3) |
| A+B, T342 | 3343 | 47.8 | 15.3 | 63.1 | +0.0 (-1.6 to +1.7) |
| A+B, recount | 3343 | 47.8 | 15.3 | 63.1 | +0.0 (-1.6 to +1.6) |

B's lower end is +0.1 in T342 and -0.0 here. The gap is inside draw noise (tolerance 0.42), but it
means "B's interval excludes 0" does not survive a change of seed. F341 does not claim it.

The planted-copier and T331 control rows were not recounted (out of scope).

## Blind pass

Committed in `a6bec972`, before T342's code was opened (`recount.txt`, and the `blind` column of
`checks.csv`). It gave the same call but not the same numbers: 1,152 A and 2,201 B pairs, A
difference -3.8, A+B -0.2 (-1.9 to +1.4). The gaps come from the unstated steps below.

## Unstated steps

`unstated.csv` lists each step the report, task row and F341 leave open, with the effect of putting
my blind choice back one step at a time. The ones where T342 differs from my choice:

| Step | T342's convention | Effect of my choice instead |
|---|---|---|
| Words kept | only words that are all a-z | 10 deciding checks fail |
| Window order | pair with the farthest of the 3 previous words | 8 fail |
| Insertion or deletion in a run | first glyph is tried first | 5 fail |
| `<~>` | removed, joining the words | 2 fail |
| Paragraph breaks | `<%>`, any `@` locus or a new page; `<$>` ignored | no printed value moves |
| Upper interval end | sorted value 1950 | A's upper end moves 0.1, still passes |
| Seed | 342, shared with the control runs | not reverted |

The farthest-first window matters only when two of the three previous words are one edit away. It
is a choice the report does not state, and it moves A's difference by 0.5 points. No choice tested
here changes the call.

## Loader and data

The loader files T342 uses are unchanged since its results commit `ca19695`, so the logged and
committed loaders are the same. They already keep letters inside `{...}`.

T342's script reads `voynich_20261028/data/ZL3b-n.txt`, which is not in this repo. The recount read
`dl/ivtff/ZL3b-n.txt`, sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`.
The exact match of counts is the evidence that the two agree.

## Text slips in T342's files

1. `scripts/t342_near_repeats.py:3`: the docstring says local pairs are compared with one-edit
   pairs "drawn at random". The code sums over all one-edit type pairs; nothing is drawn.
2. `tasks.csv:343`: the hypothesis says the pairs' junction context "explains the change". The rule
   and the script never test junctions. F341 makes no junction claim.

## Commands

All with python3.14, from the worktree root, one process.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1421_recount.py > results/t1421/recount.txt` | 0 |
| the same again, `cmp` against `recount.txt` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1421_reviewed.py > results/t1421/reviewed.txt` | 0 |
| the same again, `cmp` of `reviewed.txt`, `checks.csv`, `unstated.csv` | 0 |

The fast background pairing was checked against an all-pairs loop on 900 A types: same 1,077 pairs
and same weighted sums.

## Independence and deviations

- Before the blind commit I read only the issue, `results/t342.md`, the two task rows, F341 and the
  raw ZL file. I did not open T342's script, imports or logs.
- In earlier tasks I read t201_205.py, t156_161.py, t162_169.py, t184_192.py, t177_183.py,
  t193_200.py, t062_burst.py, t252_joins.py, vx.py and T142's and T146's scripts. None is T342's
  script. I do not remember T342's code from any of them.
- The issue names surface-laptop-4 and Python 3.10. The coordinator assigned this to the Mac mini,
  and it ran under Python 3.14.
