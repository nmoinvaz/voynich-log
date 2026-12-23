supported

# T1150: replay of T480 (F581)

T480's two scripts, unchanged, give all five result files byte for byte. Every number in F581
matches. One sentence of F581 joins numbers from two different splits (below).

## Files

| File | Logged (`results/t480/`) | Replayed (`replay/t480/`) | Match |
|---|---|---|---|
| t480.md | a2c6221b | a2c6221b | yes |
| t480.json | 78e9f8f2 | 78e9f8f2 | yes |
| mark_share.svg | c88a4edd | c88a4edd | yes |
| control_latin.lines.jsonl | 4a13bb99 | 4a13bb99 | yes |
| control_italian.lines.jsonl | 3965ed14 | 3965ed14 | yes |

Hashes are the first 8 characters of SHA-256, and each pair also passed `cmp`. The two JSONL files
are over 100 kB and not committed (`replay/texts.sha256`).

## Findings row F581

| Number | Logged | Replayed | Match |
|---|---:|---:|---|
| Control purity, Latin and Italian, S1 and S2 | 100% | 100.00% | yes |
| Control recall, Latin / Italian | 99.4% / 100% | 99.42% / 100.00% | yes |
| Controls, S2 MM / initial | 0 / 0 | 0.00% / 0.00% | yes |
| Voynich A, best MM (S1) | 0.07% | 0.07% | yes |
| Voynich B, best MM (S1) | 0.07% | 0.07% | yes |
| Voynich A, words starting with a mark (S2) | 5.8% | 5.83% | yes |
| Voynich B, words starting with a mark (S2) | 8.0% | 8.00% | yes |
| Voynich A, S2 class | k l m n r | k l m n r | yes |
| Voynich B, S2 class | f m n p r y | f m n p r y | yes |
| Voynich A, S2 MM / initial | 0.51% / 6.86% | 0.51% / 6.86% | yes |
| Voynich B, S2 MM / initial | 1.26% / 8.61% | 1.26% / 8.61% | yes |
| Plain letters, S2 MM | 1.65-5.05% | 1.65%, 5.05% | yes |
| Plain letters, S2 initial | 9.6-10.5% | 9.58%, 10.50% | yes |
| Floor on the control share | 1% | 1.00% | yes |
| Verdict | undecided | undecided | yes |

## Text disagreement

`findings.csv`, row F581, finding column: "the best 'mark' class never follows itself (0.07% of
mark tokens) but starts words often (5.8% of A's words and 8.0% of B's ...)", followed by the
classes k l m n r and f m n p r y.

- 0.07% is the S1 class (A: ckh cth f k m n p r t; B: k m n q r t). That class starts 14.43% of
  A's words and 25.47% of B's.
- 5.8%, 8.0% and the quoted letters are the S2 class, whose MM is 0.51% (A) and 1.26% (B).

The row's numeric column and `t480.md` keep the two apart. The verdict does not change.

Also: "plain Latin and Italian letters also pass the mark-after-mark line" holds under S1 (1.03%,
0.33%). Under S2, Latin letters do not pass (5.05%, line 2%).

## Commands

Worktree root, `py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }`,
`WORK` an empty scratch folder.

| Command | Exit | Time |
|---|---:|---:|
| `py scripts/t480_abugida.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK ~/Source/voynich-log/dl results/t1150/replay/t480` | 0 | 5 s |
| `py scripts/t480_graph.py results/t1150/replay` | 0 | - |

Output: `replay/run.log`, `replay/graph.log`. One process, no patched script, no wrapper, no solver.
The research checkout was at 816e49d8.

## Scope

A full replay with the same code and data. It shows the numbers reproduce, not that the method or
the reading of them is right.
