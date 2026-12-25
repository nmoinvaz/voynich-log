## T469: positional forms, backwards and mirrored text under the word-halves segmenter

**Verdict: mixed.** Reversed words (c) are refuted. Mirrored lines (d) are undecided. The m->r (a) and k/t (b) variants are control-failed, so their Voynich text was not scored. No variant has a candidate language.

Plan: [plan.md](plan.md), pushed before any judged value. Issue #85.

![Positive controls per variant](t469_controls.svg)

### Deciding values

Positive control: share of Naibbe letters recovered, median of 3 seeds.

| Variant | Undone (need >= .60) | Not undone (need < .60) | Control |
|---|---:|---:|---|
| (c) words reversed | .907 | .138 | pass |
| (d) lines mirrored | .907 | .115 | pass |
| (a) final m as r | .910 | **.900** | fail |
| (b) k/t merged | **.148** | .150 | fail |

Voynich, for the variants that passed:

| Variant | Solvable controls (need >= 8 of 16) | Best A: share, lead | Best B: share, lead | Candidate (share >= .5, lead >= .2) | Verdict |
|---|---:|---|---|---|---|
| (c) | 9 | Polish .114, .093 | Hungarian .053, .005 | none | **refuted** |
| (d) | 6 | German .021, .010 | Dutch .070, .015 | none | **undecided** |

All controls, shares and text samples are in [tables.md](tables.md). No variant had a candidate, so no Timm text was scored (`timm.jsonl` is empty).

For scale, T538 found a best share of .099 with no transform (F772). Neither (c) nor (d) moves much from that.

### The two failed controls

- **(a)** The plant changes 2.0% of Naibbe words, so undoing it cannot change a reading. This was stated in the plan and in the ETA message before the run. The control cannot show whether the pipeline needs the undo.
- **(b)** The pipeline reads .148 even with the merge applied to the cipher. A one-letter-per-unit reading with true splits could reach .943 ([ceiling.json](ceiling.json)), so the merged cipher does not itself rule out a reading. The pipeline fails on it: blind splits match on .92-.93 of words. This ceiling is a diagnostic added after the result and judges nothing. Whether the search or the letter objective fails was not tested.

### Checks

- **Loader:** with no transform, layouts A and B equal T538's (`design.log`).
- **Against T538:** the three untouched-Naibbe rows equal `results/t538/naibbe.jsonl` in every field but `variant` and `arm`, text included. T538 ran on x86, this on arm64.
- **Plant:** the script asserts that undoing each plant restores the cipher exactly. The (b) cipher differs from Naibbe only in t written as k.
- **Set order:** everything handed to the solver (33 jobs) hashes the same under `PYTHONHASHSEED` 0-4 (`inputs.txt`, sha256 `6c99f91dbd9ff267`).

### What departed from the plan

- **The byte-identity rerun was not run.** The coordinator dropped it, on the grounds that the same pipeline reproduced byte for byte in T538. I found no such record for T538 in `results/t538/` or on #154. The repo records exact reproductions of this pipeline for T423 (F483) and T427 (F510). The T538 rows matched above are a partial check. The control and Voynich outputs of this task were computed once. The rerun had started, and was stopped before it wrote a row.
- **The plan expected (b) might fail on the second clause.** It failed on the first.

One bug was caught before any solve. Importing `t381_clean_decode` replaces T423's layout loader with one that always applies m->r. The design check failed, and the script now restores the loader.

### Limits

- (c) rules out only ciphers whose word splits the mdl segmenter finds (F666, F1881).
- 7 of 16 controls were unsolvable in (c), 10 in (d). Latin was unsolved in both (.15), so a Latin reading would be missed.
- (d) and (c) differ only in word order within lines, yet solve 6 and 9 controls. Solvability near the bar depends on text order at this budget.
- (a) and (b) are untested here, not refuted.
- One transcription (ZL3b). Bible language models only.

### Commands

`solver/` at `73d38a1cb`, `cargo build --release`, exit 0. `<scratch>` is a folder outside the repo.

| Command | Exit |
|---|---|
| `sh scripts/t469_run.sh results/t469 design` | 0 |
| `sh scripts/t469_run.sh <scratch>/smoke smoke` | 0 |
| `sh scripts/t469_run.sh results/t469 naibbe rev mirror` | not captured |
| `sh scripts/t469_solve.sh results/t469 rev mirror` (control, voynich, timm, report) | 0, 0, 0, 0 |
| `sh scripts/t469_run.sh results/t469 naibbe kt` | not captured |
| `sh scripts/t469_run.sh results/t469 naibbe mr` | not captured |
| `python3.14 -B -s scripts/t469_ceiling.py ~/Source/voynich-research ~/Source/voynich-log/dl results/t469` | 0 |
| `sh scripts/t469_run.sh results/t469 report` | 0 |
| `sh scripts/t469_inputs.sh <scratch>/inputs` (5 seeds) | 0 each |
| `python3.14 -B scripts/t469_graph.py` | 0 |

The three `naibbe` runs were started detached and their exit codes not recorded. Their logs hold no error and every expected row is present.

The whole task took about 2 h of solver time on the 18-core mini at 4 workers, against an estimate of 6.5 to 9.5 h.
