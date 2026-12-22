# T607 plan: which of the scribe's habits hides the text from a solver?

Issue #223. Fixed before any solve. The Voynich is never read.

## Question

Naibbe reads blind once its splits are re-chosen (T597: .903 to .974). T580 does not (.122 to .140). T580's scribe adds four habits that Naibbe lacks:

- several tables, chosen through a chart;
- the inner pen lift;
- the two-unit cap with run-on;
- fewer tables on the desk.

If one habit hides the text, removing it alone makes T580 readable blind.

## Text and solver

Every variant writes Genesis Latin, B layout, seed 900 for text 0, and the 23,000-word cut T587 used (`t587_adapter.convert`). Solver as T538 and T597: T347 Rust, order 5, Latin Bible letter model, init noise .001, 1,000,000 moves x 128 restarts, units seen 5+ times. `VOYNICH_ANNEAL` is `solver/target/release/anneal`, built with `cargo build --release`.

Accuracy counts a letter only where its word's split equals the true split (T587's score). Split match is the share of word tokens split as the cipher did.

## Variants and generator calls

`scripts/t607_gen.py` imports T579's `place`, T580's `make` and T587's recorder, and edits none of them. One variant per process, `PYTHONHASHSEED=0`. Each writes `{variant}_B_units.jsonl` (T587's unit records), `{variant}_B.lines.jsonl`, `{variant}_B.layout.json` and `{variant}_B_gen.json`.

| Variant | Key | Exact call |
|---|---|---|
| As is | `t580` | `t580.make(0.25, "B", 0.05, 900)` |
| No inner lift | `no_lift` | `t580.make(0.25, "B", 0.0, 900)` |
| No run-on | `no_runon` | `t580.make(0.0, "B", 0.05, 900)` |
| No cap and no run-on | `no_cap` | `t579.make(("t572", 0, "B", 0.05, 900))` with T579's own unpatched `place`, desk of 4 tables (T572's scribe at the same p_h) |
| Six tables | `six_tables` | `t580.make(0.25, "B", 0.05, 900)` with `t579.TABLES = 6` |
| Chart off | `chart_off` | `t580.make(0.25, "B", 0.05, 900)` with `t489_fusion.Q["B"] = 0` (cards only) |
| Three tables | `three_tables` | `t580.make(0.25, "B", 0.05, 900)` with `t579.TABLES = 3` |

Notes.

- T580's patched `place` ignores the cap when x is 0 and forces 2, so `no_cap` uses T579's saved original `place`. `no_cap` is checked byte for byte against T572's own `make((4, "B", .05, 900))` (`t572_ref`).
- `chart_off`: T580's `word()` draws a card when q is falsy, so q 0 is cards only.

### Deviation: three tables in place of one

The issue asks for one table (k 1). The generator cannot be set that way, and k 2 fails too. Both errors come from `t461_naibbe_state.py:81`, found by running `t580.make(0.25, "B", 0.05, 900)` with the desk set to k tables, seed 900:

| Desk k | Result |
|---:|---|
| 1 | `RuntimeError: no unambiguous spelling for eu` |
| 2 | `RuntimeError: no unambiguous spelling for ee` |
| 3 | generates, 23,022 words |

The coordinator decided on #223: use k 3, the fewest tables that generate, and count it as one variant. The rule is unchanged. The variant is called "three tables" everywhere.

## Arms

Each variant runs three seeds (0, 1, 2) at the budget above.

| Arm | What runs | Output |
|---|---|---|
| True | T587's `true` arm on the variant's unit file (token-level true splits) | `true.jsonl` |
| mdl (blind) | T423's mdl segmenter, one solve. This is round 0 of the loop | `main.jsonl`, round 0 of `{variant}_mdl_s{seed}` |
| Loop | T597's loop from the mdl start: solve, re-split every word type, repeat. Stop when a round re-splits at most 1% of word types, or after round 8 | `main.jsonl`, `{variant}_mdl_s{seed}` |
| Ceiling | T597's type-level true start (each word type takes its modal true split), round 0 only | `main.jsonl`, `{variant}_ceil_s{seed}` |

Random streams are T587's and T597's. For "as is" the run names and streams equal T597's `t580_mdl_s{seed}`, so its loop must equal T597's rows.

Per variant, seed and round the log has split match, accuracy and the number of types re-split. `t607.md` reports the loop's final accuracy as a share of the variant's ceiling median.

## Controls (run first)

1. Generator. "As is" regenerates `results/t580/B_seed900` (lines and layout) byte for byte, and its unit records equal `results/t587/t580_B_units.jsonl`. "No cap" equals `t572_ref`.
2. "As is" round 0 on seeds 0, 1, 2 equals T587's mdl arm (accuracy .126, .138, .132 and the same split match).
3. The Naibbe loop control from T597 (seed 0, mdl start) still reaches at least .85 and stops by rule.

If any control fails, stop and report. The main run does not start.

## What each scribe wrote

For each variant `t607.md` reports the share of written words that hold 1, 2 and 3+ cipher units, and the share of entries (plaintext units) whose prefix and suffix sit in two written words. It gives that share for all entries and for pair entries only.

## Rule (fixed before running)

Loop median means the median over seeds of the loop's final accuracy.

| Verdict | Condition |
|---|---|
| Favored (one habit hides it) | Removing exactly one habit lifts the loop median to at least .60, while "as is" stays at or below .25 |
| Refuted | No variant's loop median exceeds .25 |
| Undecided | Otherwise |

Reading of the rule.

- The six variants other than "as is" each count as a removal. "No cap and no run-on" removes both knobs of the one listed habit, "the two-unit cap with run-on". "Three tables" is the fewer-tables habit pushed the other way from T580's four, as decided on #223.
- "Refuted" is checked over all seven loop medians, "as is" included.

## Stop conditions

- A control fails.
- A solve exits non-zero.
- A variant's generator cannot be set as stated. Report it, do not substitute.

## Outputs

`results/t607/`: `plan.md`, `control.jsonl`, `control.md`, `main.jsonl`, `true.jsonl`, the variants' generated files, `t607.md`, `t607.svg`. The SVG shows loop accuracy per variant, with the "as is" and Naibbe values marked. Scripts: `scripts/t607_gen.py`, `t607_loop.py`, `t607_run.sh`, `t607_graph.py`.
