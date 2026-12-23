# T1150 plan: replay of T480 (F581)

Written before any replay output.

## Commands

From the worktree root, scripts unchanged, one process, `nice -n 10`. No path patch or wrapper is needed.

```sh
py() { nice -n 10 uv run -q --no-project --with numpy python -I -B "$@"; }
py scripts/t480_abugida.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK ~/Source/voynich-log/dl results/t1150/replay/t480
py scripts/t480_graph.py results/t1150/replay
```

`WORK` is an empty scratch folder. Seed 480 is fixed in the script. The research checkout is at
816e49d8 (clean). No solver is called.

## Run time and scope

One timing step (import, then encode and split the Latin control, nothing printed but the time):
1.1 s. The full script runs ten such splits and should take under 5 minutes. No subset.

## Comparison

- `t480.md` and `t480.json`: byte comparison, then number by number if they differ.
- `control_latin.lines.jsonl`, `control_italian.lines.jsonl`: over 100 kB, so only hashes are
  committed (`replay/texts.sha256`), compared with the files under `results/t480/`.
- `mark_share.svg`: the footnote names the host and `data_graphs.py` changed after T480, so it is
  compared by its plotted values and is not decisive.
- Findings row F581: every number in it.

Decisive: every number in `t480.json`, `t480.md` and F581. No drift value is involved.
