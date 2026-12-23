# T1045: replay of T379

**Supported.** T379's script, rerun unchanged, writes both result files and both logs byte-identical to `results/t379/`.
Every F392 number the script prints matches. Full replay, no subset, against the plan in `plan.md`.

## Files

| File in `results/t379/` | Replay in `results/t1045/replay/` | `cmp` |
|---|---|---|
| t379_ZL3b-n.md | t379_ZL3b-n.md | identical |
| t379_IT2a-n.md | t379_IT2a-n.md | identical |
| zl.log | zl.log | identical |
| it.log | it.log | identical |
| done.txt (zl exit 0, it exit 0) | done.txt | same two lines, plus two for the length match |

## F392 numbers

Difference is edge share minus mid-line share. ZL unless marked.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| sh: line-initial words | 183 | 183 | yes |
| sh: rest is a mid-line word, edge / mid | 78% / 56% | 78% / 56% | yes |
| sh: difference, z | +.22, 5.6 | +.22, 5.6 | yes |
| ch: words | 137 | 137 | yes |
| ch: edge / mid | 76% / 63% | 76% / 63% | yes |
| ch: difference, z | +.13, 3.1 | +.13, 3.1 | yes |
| A: sh difference (z) | +.15 (3.2) | +.15 (3.2) | yes |
| A: ch difference (z) | +.20 (4.0) | +.20 (4.0) | yes |
| B: sh difference (z) | +.21 (4.0) | +.21 (4.0) | yes |
| B: t difference (z) | +.17 (3.6) | +.17 (3.6) | yes |
| IT2a sh: words, edge / mid | 182, 77% / 46% | 182, 77% / 46% | yes |
| IT2a sh: difference, z | +.31, 7.9 | +.31, 7.9 | yes |
| End side o (z) | +.24 (3.2) | +.24 (3.2) | yes |
| End side l (z) | -.10 (-4.5) | -.10 (-4.5) | yes |
| Control: plain Latin lead-ins | none | none | yes |
| Control: planted e, alone / mid | 76% / 9% | 76% / 9% | yes |
| Control: planted e, z | 50.6 | 50.6 | yes |
| Verdict line, ZL and IT2a | sh only | sh only | yes |
| y, s, d, t lead-in at line starts | none | none | yes |

## Post hoc numbers (not in the verdict)

No script was committed for these. `scripts/t1045_lenmatch.py` rebuilds them from T379's loader and units.

| Number | Logged | Rebuilt | Match |
|---|---|---|---|
| sh length-matched, ZL / IT2a | +.13 / +.23 | +.130 / +.235 | yes |
| ch length-matched, ZL / IT2a | +.13 / +.13 | +.131 / +.135 | yes |
| sh mean length, line-initial / mid-line | 3.85 / 3.97 | 3.85 / 3.97 | yes |
| "stays positive at every length" | every length | lengths 2 to 7 only | no |

## One disagreement with the text

F392 says the sh gap "stays positive at every length". In the rebuild it is negative at lengths 8 and 9, in ZL and in IT2a.
Those cells hold 1 or 2 line-initial words each (ZL: 2 and 1, -.27 and -.20; IT2a: 1 and 1, -.23 and -.20).
It is positive at every length from 2 to 7 (ZL +.005 to +.415; IT2a +.126 to +.412).
The original may have pooled the long words; without its script this cannot be settled.
ch is also negative at length 4 in IT2a (-.02, 36 line-initial words), though F392 does not claim this for ch.

## Commands and exit codes

From the worktree root: `timeout 3600 sh scripts/t1045_run.sh results/t1045/replay` (exit 0).

| Step inside the run script | Exit |
|---|---|
| t379_lead_in.py, ZL3b-n | 0 |
| t379_lead_in.py, IT2a-n | 0 |
| t1045_lenmatch.py, ZL3b-n | 0 |
| t1045_lenmatch.py, IT2a-n | 0 |

No old script was changed or copied. No wrapper was needed, since T379 has no multiprocessing pool.
