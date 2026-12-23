# T1014: replay of T635 (#617)

Full replay, no subset. One process, `nice -n 10`, from the worktree root.
T635's scripts run unchanged; their shuffle seed (586) and draw count (2,000) come
from `scripts/t586_openings.py`. No path patch or worker wrapper is needed, since
neither script uses a pool.

Timing step: import and load 0.24 s, 200 shuffles of ZL3b A 0.12 s. Expected
total under 1 minute. Time cap 10 minutes per command.

Inputs: ~/Source/voynich-research at 816e49d8
(`ZL3b-n.txt` sha256 bf5b6d4a..., `IT2a-n.txt` 7f27a8b0...),
~/Source/voynich-log/dl, stored `results/t586/t586_{A,B}.json`.

Python is `uv run -q --no-project --with numpy python -I -B`.
ARGS is `~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl`.

| Command | Output in `results/t1014/replay/` | Expected exit |
|---|---|---:|
| `scripts/t635_adjacent.py ARGS` | `t635.md` | 0 |
| `scripts/t635_boundaries.py ARGS` | `boundaries.md` | 0 |
| `scripts/t635_adjacent.py ARGS --mutate=self` | `mutate_self.txt` | nonzero |
| `scripts/t635_boundaries.py ARGS --mutate=position` | `mutate_position.txt` | nonzero |

The first two commands run twice. Each output is compared byte for byte with
`results/t635/`, then each number in F710 with the replayed tables.
