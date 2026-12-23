# T1224 · Does T757 reproduce on a replay of its own scripts? (#827)

**supported**: every decisive number reproduces. Of 166 replayed files, 165 are byte-identical to
T757's. The other differs in one control cell that follows Python's hash seed, declared not decisive
in [plan.md](plan.md) before any run.

Scope: the full replay, no subset. Both inputs (full and shared joining), all 38 panel jobs on each,
the gate, the split, ending, panel and graph scripts, and every deliberate fault in T757's README.

## Compared files

Each replayed file under `replay/` against `results/t757/`, byte for byte
([compare.tsv](replay/compare.tsv)).

| Files | Count | Identical | Differ |
|---|---:|---:|---:|
| `control.md`, `inventory.md`, `coverage.md`, `split.md`, `ending.md`, `panel.md` | 6 | 6 | 0 |
| `end-original.json`, `end-full.json`, `end-shared.json` | 3 | 3 | 0 |
| `t757.svg` | 1 | 1 | 0 |
| `full/` job outputs and markers | 78 | 77 | 1 |
| `shared/` job outputs and markers | 78 | 78 | 0 |

The four files over 100 kB are not committed. Their hashes in
[texts.sha256](replay/texts.sha256) equal those of T757's committed copies.

## Compared numbers

Logged is T757's README and F855.

### Panel verdicts (`panel.md`)

| Input | Replicate | Weaker | Contradict | Untestable | Among testable | Verdict | Replayed |
|---|---:|---:|---:|---:|---:|---|---|
| Original | 44 | 0 | 0 | 0 | 44/44 | stands | same |
| Full | 37 | 5 | 1 | 1 | 37/43 | in doubt | same |
| Shared | 38 | 1 | 0 | 5 | 38/39 | stands | same |

### Changed rows

| Number | Logged | Replayed | Match |
|---|---|---|---|
| full, contradicts | 10c | 10c | yes |
| full, untestable | 4a | 4a | yes |
| full, weaker | 1f, 2b, 6a, 9a, 9b | 1f, 2b, 6a, 9a, 9b | yes |
| 1f unclear tests of 10 | 3 (A a/o, A l/r, B k/t) | 3 (A a/o, A l/r, B k/t) | yes |
| 2b B z, full | misses | −3.1 | yes |
| 6a peak / highest control, full | control over half the peak | +.051 / +.044 | yes |
| 9a, 9b z, full | just short of 5 | 4.80, 4.81 | yes |
| shared, weaker | 1b | 1b | yes |
| shared, untestable | five, 11d among them | 2a, 2b, 4a, 4c, 11d | yes |
| 1b B grid, shared (`t225.out`) | a1b0 over a1b1, both .226 | a1b0, both +0.226 | yes |
| T327 negative cells / allowed, shared | 6 / 3 | 6 / 3 | yes |
| 4a line-break z, three inputs | −1.2 | −1.2 | yes |
| 4a planted all z / limit, full | over | 5.0 / 3.7 | yes |
| 4a planted unmarked z / needed, shared | short | 2.8 / 3.0 | yes |
| 11d Timm lower endpoint, shared | +0.000233118 | +0.000233118 | yes |

### Row 10c

| Input | Label words | Closing share | Matched text | 99% interval | Replayed |
|---|---:|---:|---:|---|---|
| Original | 1,072 | .924 | .940 | .921 to .957 | not rerun, same as T646's stored file |
| Full | 1,032 | .922 | .950 | .931 to .966 | same |
| Shared | 1,072 | .924 | .940 | .922 to .957 | same |

### Row 7b (`ending.md`)

| Section | Input | Mean R | Change | Paired SE | Change in SE | Replayed |
|---|---|---:|---:|---:|---:|---|
| A | Full | .037231 | −.011678 | .021504 | −.543 | same |
| A | Shared | .048782 | −.000126 | .012482 | −.010 | same |
| B | Full | .060037 | +.010655 | .038565 | +.276 | same |
| B | Shared | .046683 | −.002699 | .006769 | −.399 | same |

### Inventory (`inventory.md`)

| Input | Commas removed | Pieces affected | Groups formed | Tokens | Changed loci | Replayed |
|---|---:|---:|---:|---:|---:|---|
| Original | 0 | 0 | 0 | 39,026 | 0 | same |
| Full | 2,748 | 5,197 | 2,449 | 36,278 | 1,833 | same |
| Shared | 261 | 499 | 238 | 38,765 | 223 | same |

| Number | Logged | Replayed | Match |
|---|---|---|---|
| readable glyphs lost, full, A / B | 64 / 60 | 64 / 60 | yes |
| readable glyphs lost, shared | 0 | 0 | yes |
| T646 as-read table | byte for byte, 44 of 44 | byte for byte, 44 of 44 | yes |

The README's "223 of 227 lines" takes 227 from T744. T757's scripts recompute only the 223.

## The one difference

| Where | T757 | Replay |
|---|---:|---:|
| `full/all/t419b/t419b.md:24`, layout A, no-class plant Q3 | .40 | .39 |

Cause: `plant_none` in `scripts/t419b_paradigms.py:155` walks a set of strings while drawing from
the seeded generator. Python's hash seed decides which body gets which permutation, and T757's
runner starts each job with `-I`, so the seed is random.

[Eleven runs under seeds 0 to 9](t419b_seeds.txt) on the full input:

| Layout | No-class plant Q3 | Must be under | Control |
|---|---|---:|---|
| A | .38 to .40 | .43 | passes every time |
| B | .34 to .35 | .39 | passes every time |

Seeds 7 and 8 give T757's `t419b.md` byte for byte. Row 1h, which reads this file, contradicts
only if the manuscript's .59 is at or below the value, so its call cannot move.

## What it took to run

T757's README command does not run as written on this machine. The scripts are unchanged; the
wrapper changes three things.

| Missing here | Replacement |
|---|---|
| `~/Source/negative-mass/.venv` | `uv` Python 3.14.10 with NumPy 2.5.5 |
| Most Bibles in `dl/bible` (19 XML files) | `dl/bible-corpus/bibles` (108), declared before the run |
| `dl/gaskell/gib` | the 38 pinned samples, see the plan's amendment |

The first run of each panel stream stopped in t402 for want of the gibberish samples. It resumed
after the 24 finished jobs. The first `after` run left `graph` at exit 1: my wrapper kept a
relative path after `cd` and did not copy `panel.md` into the tree. No T757 script was at fault.
The fixed wrapper reran the whole step ([first log](replay/logs/run-first.log)).

## Commands and exit codes

From the worktree root:

```sh
scripts/t1224_run.sh setup results/t1224/tree results/t1224/replay
scripts/t1224_dl.sh
for s in gate full shared after; do scripts/t1224_run.sh $s results/t1224/tree results/t1224/replay; done
python3.14 -I -B scripts/t1224_compare.py
scripts/t1224_t419b_seeds.sh OUTDIR > results/t1224/t419b_seeds.txt
```

`full` and `shared` ran side by side. No solver was called.

| Step | Exit | Seconds |
|---|---:|---:|
| `t734_joined.py --control` | 0 | 61 |
| `t757_input.py` | 0 | 2 |
| `t757_coverage.py` | 0 | 0 |
| `t757_rows.py full`, to t402 | 1 | 836 |
| `t757_rows.py shared`, to t402 | 1 | 861 |
| `t757_rows.py full`, resumed | 0 | 117 |
| `t757_rows.py shared`, resumed | 0 | 117 |
| `t757_split.py` | 0 | 1 |
| `t757_end.py` | 0 | 56 |
| `t757_end.py report` | 0 | 1 |
| `t757_panel.py` | 0 | 0 |
| `t757_graph.py` | 0 | 0 |

All 13 deliberate faults exit 1, each with its intended message
([logs](replay/logs/)): `t757_input.py` archive, cut, mask, chain, pair and edge;
`t757_coverage.py` record; `t757_rows.py` input; `t757_end.py` pair; `t757_panel.py` rule, control
and plant; `t757_split.py` seed.
