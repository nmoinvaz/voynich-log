supported: T873 reproduces. The four CSVs are byte-identical and every number in
`results/t873/README.md` and F958 matches. The comparison is still untestable.

# T1248 · Replay of T873

Full replay of seed 873, no subset. Base origin/main d1e1008a, research checkout 816e49d8, one
process. The plan was committed first (2e4d0dca).

## Files

| File | Against `results/t873/` |
|---|---|
| coverage.csv | byte-identical |
| gate.csv | byte-identical |
| margins.csv | byte-identical |
| trials.csv | byte-identical |

No replayed file differs. `replay/gate.log`, `verify.log` and `mutate.log` are new: T873 committed
no logs, so they have nothing to be compared with.

## Numbers

| Quantity | Logged ZL3b | Replayed ZL3b | Logged IT2a | Replayed IT2a | Match |
|---|---:|---:|---:|---:|---|
| T322 stacked pairs | 3,184 | 3,184 | 3,174 | 3,174 | yes |
| T322 displaced pairs | 65 | 65 | 66 | 66 | yes |
| Numeric P0/P1 loci | 3,908 | 3,908 | 3,907 | 3,907 | yes |
| Later lines | 3,210 | 3,210 | 3,201 | 3,201 | yes |
| Eligible lines | 3,173 | 3,173 | 3,185 | 3,185 | yes |
| Mixed pages | 6 | 6 | 6 | 6 | yes |
| P1 openings kept | 50 | 50 | 51 | 51 | yes |
| P0 openings kept | 101 | 101 | 106 | 106 | yes |
| Null calls of 200 | 3 | 3 | 3 | 3 | yes |
| Plant calls of 200 (bar 160) | 106 | 106 | 110 | 110 | yes |
| Exact plant power | 57.23% | 57.229736% | 57.42% | 57.421552% | yes |
| Largest significant X | 5 | 5 | 5 | 5 | yes |

F958's "about 50 P1 and 100 P0" and "57%" agree with these. Its T322 counts also agree with
`results/t322_ZL3b-n.md` and `results/t322_IT2a-n.md`. No text slip found. No observed y/t split
was computed.

## Commands

From the worktree root, with REPO=~/Source/voynich-research, DATA=~/Source/voynich-log/dl and
PY="nice -n 10 uv run -q --no-project --with numpy python -I -B". Each was capped at 600 s.

| Command | Exit | Meaning |
|---|---:|---|
| `$PY scripts/t1248_t873_gate.py "$REPO" "$DATA/bible" scripts "$DATA"` | 2 | power stop, CSVs written |
| `$PY scripts/t873_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --verify` | 2 | unchanged script: all four CSVs match, power stop |
| `$PY scripts/t1248_t873_gate.py "$REPO" "$DATA/bible" scripts "$DATA" --mutate=promote` | 1 | fixture fails as intended |

`scripts/t1248_t873_gate.py` changes one line of the original, the output folder. T873's README
gives the commands with `python3`; numpy was added here because the import chain
(t862_gate, t653_agreement) needs it.
