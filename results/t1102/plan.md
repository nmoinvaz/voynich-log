# T1102 · Replay of T725: plan

Plan for [#705](https://github.com/nmoinvaz/voynich-log/issues/705). Committed before the gate and score replays.

## Revisions

- Ledger: origin/main 1c54f06a. Research checkout: 816e49d8. No solver is called.
- Python 3.14 and numpy 2.3.5, the pins in results/t725/README.md. One process at nice -n 10.

## Scope

The full replay: gate, score and graph, with the scripts' own seeds. No subset. The logged run took about 15 s each
for gate and score. The only step run so far is `fixture` (exit 0, 7.5 s wall, no manuscript score).

## Path patches

Two sed-patched copies, so nothing is written under results/t725/:

- scripts/t1102_t725_units.py: observed.json is written to results/t1102/replay/.
- scripts/t1102_t725_graph.py: reads and writes results/t1102/replay/.

## Commands

From the worktree root:

```sh
run_units() {
    nice -n 10 uv run -q --no-project --python 3.14 --with numpy==2.3.5 python -I -B scripts/t1102_t725_units.py \
        ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl "$@"
}
run_units gate > results/t1102/replay/gate.md
run_units score > results/t1102/replay/tables.md
nice -n 10 python3 -B scripts/t1102_t725_graph.py > results/t1102/replay/graph.txt
```

Then `run_units score --mutate=F` for F in unit, tail, bh, plant, verdict, length. The old result file says each stops
the run.

Each step is capped at 10 minutes.

## Comparison

- gate.md, tables.md, observed.json and t725.svg byte for byte against results/t725/.
- Every number in results/t725/README.md and in findings row F817 against the replayed tables.
- observed.json is over 100 kB. Its hash goes to results/t1102/replay/texts.sha256 and the file is not committed.
- t725.svg has a footnote naming the machine. A difference confined to that line is not decisive.

Verdict by the issue's rule.

## Amendment before any score

The first gate run was stopped at about 9.5 minutes, before its 10-minute cap: at load about 200 the niced process had
received 33 s of CPU and printed nothing. The cap is raised to 3 hours per step. Commands, seeds and scope are
unchanged.
