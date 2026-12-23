# T1087: replay of T590

Issue #690. Plan and rule: `plan.md`.

**Verdict: supported.** T590 reproduces. Every JSON value, every generated text and every layout is identical. No
decisive number differs.

Two prose figures are off from T590's own data. Both values are the same in the old files and the replayed ones, so
neither is a replay difference and neither decides anything:

| Where | Logged | Exact value in both | Reading |
|---|---|---|---|
| F662, `findings.csv:663` | reader >= 99.12% | 99.1154% | the minimum rounded to two decimals, as `results/t590/t590.md:14` prints it |
| `results/t590/reading.md:11` | B split share about 48% on the full layout | 48.53% (median of seeds 950-954) | rounds to 49%; the section is labeled exploratory |

The other 34 figures match as printed.

## What ran

T590's scripts were run unchanged, full scope, with no patched copy. The run took 162 s with the script's 2 processes at
nice 10, on an Apple M5 Pro (T590 ran on an Apple M5). `voynich-research` was at 816e49d. No solver is called; the last
solver commit was 73d38a1c (same `solver/` as 0edb968c) and `VOYNICH_APPROX` was unset.

| Command | Exit | Seconds |
|---|---:|---:|
| `scripts/t1087_run.sh SCRATCH` | 0 | |
| `t590_section_leaves.py ... pages` | 0 | 1 |
| `t590_section_leaves.py ... controls` | 0 | 7 |
| `t590_section_leaves.py ... grid` | 0 | 127 |
| `t590_section_leaves.py ... verdict` | 0 | 27 |
| `t590_report.py replay` | 0 | <1 |
| `scripts/t1087_compare.py OLDGRID PAGES_STDOUT` | 0 | |

`plan.md` gives the full arguments. `OLDGRID` is `git archive 7b5f1af results/t590/grid`, extracted.

Added scripts: `scripts/t1087_run.sh`, `scripts/t1087_time.py`, `scripts/t1087_compare.py`.

## Every compared number

The "Numbers" column counts the numeric values in each file. `lines.jsonl` files are texts and are compared as bytes.

| File | Numbers | Result | sha256 (start) |
|---|---:|---|---|
| `A_seed950.layout.json` | 1,666 | byte-identical | 01930d2ee25d |
| `A_seed950.lines.jsonl` |  | byte-identical | b3ea0d19537e |
| `A_seed951.layout.json` | 1,679 | byte-identical | cf077e9aa720 |
| `A_seed951.lines.jsonl` |  | byte-identical | 9580a3c089a5 |
| `A_seed952.layout.json` | 1,660 | byte-identical | 2eb905696797 |
| `A_seed952.lines.jsonl` |  | byte-identical | 4e5c3ca9d606 |
| `A_seed953.layout.json` | 1,641 | byte-identical | ac5bd5a6aa1c |
| `A_seed953.lines.jsonl` |  | byte-identical | 8a04c2e05b8a |
| `A_seed954.layout.json` | 1,648 | byte-identical | 7ea2498f03ed |
| `A_seed954.lines.jsonl` |  | byte-identical | b6014ffb1aef |
| `B_seed950.layout.json` | 2,636 | byte-identical | c1ca3cb35398 |
| `B_seed950.lines.jsonl` |  | byte-identical | 3cd692696717 |
| `B_seed951.layout.json` | 2,629 | byte-identical | 8e12b41dafe8 |
| `B_seed951.lines.jsonl` |  | byte-identical | b851407a3c89 |
| `B_seed952.layout.json` | 2,604 | byte-identical | 44c0d95e7014 |
| `B_seed952.lines.jsonl` |  | byte-identical | 81a6b4d1319a |
| `B_seed953.layout.json` | 2,577 | byte-identical | e4334dec3be2 |
| `B_seed953.lines.jsonl` |  | byte-identical | 465c1daa2a9b |
| `B_seed954.layout.json` | 2,582 | byte-identical | d864d6694979 |
| `B_seed954.lines.jsonl` |  | byte-identical | 5b64a6a341b7 |
| `controls.json` | 5 | byte-identical | 73499cf6f2ef |
| `controls.md` | 179 | byte-identical | 7a7295161c4e |
| `grid.json` | 4,008 | byte-identical | 6b5b5e1b9d77 |
| `pages.json` | 784 | byte-identical | 88a5d1447046 |
| `run.log` | 779 | same lines, order and counter aside | 4ccd49ab4301 |
| `t590.json` | 350 | byte-identical | c7a73ec17d01 |
| `t590.md` | 278 | identical without the reading.md tail | c0d416235ed6 |
| `t590.svg` |  | identical without the host footnote line | 98015dafa7d4 |
| `verdict.json` | 840 | byte-identical | d2a2e62e4629 |
| `voynich.json` | 138 | byte-identical | 40a72fc53dc5 |

| Where | What | Logged | Replayed | Same |
|---|---|---|---|---|
| F662 | verdict | refuted | refuted | yes |
| F662 | B cell | x 0.5, p_h 0.05 | x 0.5, p_h 0.05 | yes |
| F662 | B edge excess, scribe | +0.268 | +0.268 | yes |
| F662 | B edge excess, Voynich half 2 | +0.251 | +0.251 | yes |
| F662 | B R, scribe | 0.157 | 0.157 | yes |
| F662 | B R, Voynich half 2 | 0.137 | 0.137 | yes |
| F662 | B edge and R in band | 5 and 5 | 5 and 5 | yes |
| F662 | B types, scribe | 2,586 | 2,586 | yes |
| F662 | B types, Voynich | 2,612 | 2,612 | yes |
| F662 | B split share, scribe | 33.1% | 33.1% | yes |
| F662 | B split share, Voynich | 30.3% | 30.3% | yes |
| F662 | B median misses | 1 | 1 | yes |
| F662 | A cell | x 0.25, p_h 0.05 | x 0.25, p_h 0.05 | yes |
| F662 | A half-2 edge per seed, range | +0.173 to +0.191 | +0.173 to +0.191 | yes |
| F662 | A edge excess, Voynich half 2 | +0.140 | +0.140 | yes |
| F662 | A edge in band | 1 | 1 | yes |
| F662 | A split share, scribe | 14.7% | 14.7% | yes |
| F662 | A split share, Voynich | 25.3% | 25.3% | yes |
| F662 | A median misses | 4 | 4 | yes |
| F662 | A best split share error | 29% | 29% | yes |
| F662 | A cell tier | none | none | yes |
| F662 | A cells x0 h.05, x.1 h.025, x.25 h.025 in band on 3/3 | yes | yes | yes |
| F662 | A half words | 6,352 / 4,842 | 6,352 / 4,842 | yes |
| F662 | B half words | 10,953 / 12,043 | 10,953 / 12,043 | yes |
| F662 | traits differing between halves | A wordmi, B drift | A wordmi, B drift | yes |
| F662 | scribe A split, full layout | 31% | 31% | yes |
| F662 | Voynich A split, whole | 33.2% | 33.2% | yes |
| F662 | T581 B seed 910 | byte-identical | byte-identical | yes |
| F662 | lowest reader | >= 99.12% | >= 99.11% | NO |
| reading.md | A best split share error | 29.2% at x 0.5, p_h 0.05 | 29.2% at x 0.5, p_h 0.05 | yes |
| reading.md | median misses of the three cells | 3 | 3 | yes |
| reading.md | split share error of the three cells | 48% to 69% | 48% to 69% | yes |
| reading.md | scribe B split, full layout | 48% | 49% | NO |
| reading.md | Voynich B split, whole | 41.2% | 41.2% | yes |
| reading.md | B h2 glyphs, scribe | 2.302 | 2.302 | yes |
| reading.md | B h2 glyphs, Voynich | 2.079 | 2.079 | yes |

grid texts: 96 of 96 byte-identical to 7b5f1af; 96 replayed
plan.md leaf table: 22 rows, 22 replayed, identical
claims: 34 of 36 same; JSON values differing: 0
texts.sha256: 107 files

- The two `NO` rows are the prose figures above.
- The graph's footnote names the host, which is the only line of `t590.svg` that differs.
- `run.log` lines arrive in a different order because the two workers finish in a different order.
- `t590.md` in `results/t590/` ends with the hand-written `reading.md`, which no script makes.
- The rows of T590's `tasks.csv` entry are design settings, not results. The grid, seeds and thresholds match the
  script's constants (read, not computed).
- F662's note on T581 B at 4,000 words belongs to F664, not T590, and was not checked.
- T590's plan commit 67cd7f9 (22:30:55) is earlier than its controls commit 26fd187 (22:31:19).

## Files

`replay/` holds the outputs under 100 kB. `replay/texts.sha256` lists the rest: the 48 grid texts and layouts, the 10
verdict texts and `grid.json`. `compare.csv` holds the logged and replayed figures.
