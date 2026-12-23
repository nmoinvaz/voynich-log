# T1013: replay of T606

**Verdict: supported.** Every number in `results/t606` and F687 reproduces.

- `t606.json` (896 values, 0 differ), `t606.md` and `controls.md` are byte-identical.
- `run.log` differs in wording only. The logged copy words the controls footer differently and lacks
  the image link and the notes block at the end. The committed script writes both into `controls.md` and
  `t606.md`, which match. The likely cause is that the logged `run.log` predates a text edit to the
  script; commit a3dc1eb8 added both together, so history cannot confirm it.
- `t606.svg` differs only in the footnote's host line (M5, 32 GB, macOS 27.0.1 logged; M5 Pro, 48 GB,
  macOS 27.2.1 here).

## Where it ran

The run was moved here from the Mac that wrote the plan. Its first run hit the 1 hour cap under load
(exit 124, seeds 980-983 done; kept in `replay_capped/`). Its second run was stopped before any output.
This run took about 3 minutes.

## Commands

From the worktree root:

```sh
mkdir -p results/t1013/replay && PYTHONHASHSEED=0 timeout 14400 nice -n 10 \
    uv run -q --no-project --with numpy python -P -s -B scripts/t1013_run.py \
    ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts \
    ~/Source/voynich-log/dl results/t1013/replay ~/Source/voynich-log/dl \
    > results/t1013/replay/run.log 2>&1; echo "exit $?" >> results/t1013/replay.exit
python3 -I -B scripts/t1013_compare.py .
python3 -I -B scripts/t1013_table.py .
```

| Command | Exit code |
|---|---:|
| replay, first run (other Mac) | 124 |
| replay, this run | 0 |
| `t1013_compare.py` | 0 |
| `t1013_table.py` | 0 |

`scripts/t1013_run.py` holds T606's pool of 2 to one worker. No T606 script was changed.

## Files

| File | Comparison with `results/t606` |
|---|---|
| `t606.json` | byte-identical |
| `t606.md` | byte-identical |
| `controls.md` | byte-identical |
| `run.log` | differs, wording only |
| `t606.svg` | differs, host footnote only |

## Compared numbers

| Section | Trait | Voynich | Model median | Seed low | Seed high | Distance | Result | Replayed |
|---|---|---:|---:|---:|---:|---:|---|---|
| A | echo peak | +0.031 | -0.011 | -0.029 | +0.031 | 0.64 | missed | identical |
| B | echo peak | +0.059 | +0.010 | -0.018 | +0.035 | 0.30 | missed | identical |
| A | same-opening O/E | 0.48 | 1.07 | 0.90 | 1.10 | 2.43 | missed | identical |
| B | same-opening O/E | 0.77 | 1.01 | 0.94 | 1.01 | 0.67 | missed | identical |
| A | opening MI z | 15.3 | -0.3 | -0.9 | 1.3 | 1.54 | missed | identical |
| B | opening MI z | 11.6 | -0.3 | -1.7 | 1.5 | 1.56 | missed | identical |
| A | same word twice O/E | 0.94 | 0.61 | 0.57 | 0.70 | 0.61 | missed | identical |
| B | same word twice O/E | 0.89 | 0.67 | 0.65 | 0.76 | 0.22 | missed | identical |
| A | partner excess | -14.66 | -1.12 | -1.95 | +0.03 | 1.35 | missed | identical |
| B | partner excess | -8.31 | -0.58 | -1.38 | +0.37 | 1.36 | missed | identical |
| AB | partner excess | -12.12 | -0.91 | -1.26 | -0.21 | 0.77 | missed | identical |
| A | nesting slope | +2.92 | +1.26 | -0.44 | +3.14 | 0.64 | missed | identical |
| B | nesting slope | +1.39 | +0.02 | -0.29 | +0.18 | 1.47 | missed | identical |
| AB | nesting slope | +1.69 | +0.07 | -0.00 | +0.75 | 0.00 | met | identical |
| A | split share at 1,000 words | 8.2% | 2.1% | 1.9% | 3.3% | 1.00 | missed | identical |
| B | split share at 1,000 words | 8.1% | 2.4% | 1.9% | 2.4% | 0.90 | missed | identical |
| A | split share at 4,000 words | 23.7% | 7.4% | 6.8% | 8.3% | 0.87 | missed | identical |
| B | split share at 4,000 words | 19.3% | 7.2% | 5.3% | 8.2% | 0.76 | missed | identical |
| A | split share at 8,000 words | 31.3% | 11.6% | 10.9% | 13.9% | 0.75 | missed | identical |
| B | split share at 8,000 words | 25.9% | 17.8% | 13.7% | 19.5% | 0.12 | missed | identical |
| A | y-initial words opening a line | 32.8% | 7.3% | 6.2% | 8.2% | 1.05 | missed | identical |
| B | y-initial words opening a line | 36.5% | 5.3% | 4.8% | 6.4% | 1.21 | missed | identical |
| A | sh lead-in difference | +0.15 | -0.06 | -0.10 | -0.01 | 2.26 | missed | identical |
| B | sh lead-in difference | +0.21 | -0.01 | -0.03 | +0.03 | 1.57 | missed | identical |
| AB | sh lead-in difference | +0.22 | -0.02 | -0.02 | +0.02 | 1.67 | missed | identical |
| A | paragraph vocabulary drop | -0.0386 | -0.0026 | -0.0128 | +0.0032 | 1.36 | missed | identical |
| B | paragraph vocabulary drop | +0.0061 | +0.0012 | -0.0060 | +0.0120 | 0.00 | met | identical |
| A | paragraph glyph-mix jump | -0.0068 | +0.0058 | -0.0090 | +0.0075 | 3.20 | missed | identical |
| B | paragraph glyph-mix jump | +0.0132 | -0.0039 | -0.0055 | +0.0049 | 0.62 | missed | identical |

| F687 number | Logged | Replayed |
|---|---:|---:|
| rows met / scored | 2 / 27 | 2 / 27 |
| Voynich values off their reported value | 0 | 0 |
| seeds | 980-984 | 980-984 |
| partner excess A+B: model, Voynich | -0.91, -12.12 | -0.91, -12.12 |
| split share at 4,000 words, A: model, Voynich | 7.4%, 23.7% | 7.4%, 23.7% |
| sh lead-in, A: model, Voynich | -0.06, +0.15 | -0.06, +0.15 |
| sh lead-in, B: model, Voynich | -0.01, +0.21 | -0.01, +0.21 |
| y-words opening lines, A: model, Voynich | 7.3%, 32.8% | 7.3%, 32.8% |
| y-words opening lines, B: model, Voynich | 5.3%, 36.5% | 5.3%, 36.5% |
| distance: same-opening, A | 2.43 | 2.43 |
| distance: sh, A | 2.26 | 2.26 |
| distance: sh, A+B | 1.67 | 1.67 |
| distance: sh, B | 1.57 | 1.57 |
| distance: opening MI z, B | 1.56 | 1.56 |
| distance: opening MI z, A | 1.54 | 1.54 |
