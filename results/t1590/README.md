## T1590: recount of T628 (local-part share of split one-offs)

**Verdict: supported.** All 138 deciding rows pass, the three gates and the call (control-failed, Voynich not scored)
follow, and F704's numbers reproduce. Plan: `plan.md`. Rows: `checks.csv`. Unstated steps: `unstated.csv`.

| Text | Section | Share with a local part | Lowest | Highest | Split one-offs | With local part |
|---|---|---:|---:|---:|---:|---:|
| model | A | 11.8% | 2.2% | 22.8% | 91 | 10.5 |
| model | B | 31.5% | 6.7% | 61.6% | 70.5 | 22 |
| planted | A | 14.7% | 0.0% | 30.6% | 39 | 6 |
| planted | B | 59.3% | 17.1% | 84.8% | 36 | 21 |
| words shuffled | A | 10.9% | 3.6% | 24.5% | 89 | 10 |
| words shuffled | B | 32.7% | 4.5% | 60.7% | 74 | 24.5 |

| Gate | A | B | Outcome |
|---|---:|---:|---|
| Planted share over model, needs 1.5 | 1.24 (SE .048) | 1.88 (SE .060) | fail |
| Words shuffled against model, within 10% | -7.8% (SE 4.1) | +3.9% (SE 4.0) | pass |

62 of the 64 compared values in `controls.json` are bit-identical. The two `flat_rel` values differ in the last float
digit (`(a - b) / b` there, `a / b - 1` here). T628's controls stage, run again, gives byte-identical `controls.json`
and `controls.md`.

### One unstated step decides the call

T628's plan takes the expected count from the "whole text of that section" and does not say which text that is for a
control. The code takes the planted text's own counts. With the model's counts instead, the planted gate passes (A
1.69, B 1.71), so the call would no longer be control-failed.

The code's reading is judged here, as the issue directs. It is also the sound one: the control then computes the same
statistic the Voynich would get, from one text's own counts. Nothing was scored on the Voynich under either reading.

### Text slips (no number fails)

1. `results/t628/plan.md:17-18` says each sample's `S.point` is checked against `S.curve`'s 4,000 point.
   `scripts/t628_local_parts.py:61-62` compares `S.point` with the script's own counts and never calls `S.curve`.
   The recount ran the missing check: it holds in all 1,200 draws.
2. `findings.csv:705` (F704): "a 4,000-word draw holds only about 70-90 split one-offs" is true of the medians.
   Single model draws hold 71-114 (A) and 36-133 (B).
3. `findings.csv:705` (F704): the "because" clause does not follow for the draw range. The A ratio of medians is 1.24
   with standard error .048, about 5 standard errors under 1.5, so spread between draws is not why the plant fails.

The second gate is less firm than the first. Its standard errors are about 4 points against a 10% bar, and reshuffling
the page list in place (an unstated step) gives -11.1% in A.

### How it was done

Counts and plan were committed and pushed before any closed script was opened (`05047709` plan, `c71f85f7` counts).

| Command (from the repository root) | Exit |
|---|---:|
| `bash scripts/t1590_run.sh <scratch>`: counts, run 1 | 0 |
| counts, run 2 | 0 |
| `cmp` of the two `counts.json` | 0 |
| `t1590_t615.py stub` (T615 unedited, `t252_joins` replaced by the recount's rule) | 0 |
| `bash scripts/t1590_after.sh <scratch>`: `t1590_t615.py real` | 0 |
| `t628_local_parts.py ... controls`, output in `<scratch>` | 0 |
| `t1590_effects.py`, `t1590_checks.py` | 0 |
| `cmp` of two runs of `checks.csv` and of `effects.json` | 0 |

Python 3.14.10, `-I -B`, one process at `nice -n 10`, on the Mac mini. The issue names Python 3.10 on
surface-laptop-4; the coordinator assigned this machine. A full count takes about 4 s. Data: `~/Source/voynich-log/dl`
and the stored T595 seed 980 texts.

The Voynich loader does not enter any compared number: the model, planted and shuffled texts come from stored files.
T615's `texts()` loads the Voynich, and nothing here reads it.

### Prior exposure

T628 reaches `t615_local_vocab`, `t592_split_size`, `t588_section_habits`, `t252_joins` and, through them, `vx.py`
and others. The runner's notes show that earlier sessions on this machine read `t252_joins.py`, `vx.py`,
`t130_133.zl_lines`, `t459_hands.page_info`, the head of `t588_section_habits.py` and excerpts of `t581`, and that one
replayed T628 (T1162). Those notes give T628's argument order and run time. None of that code was in view in this
session before the counts were pushed. No `t811` or `t742` script has been read.

Not recomputed: `explore.md` (exploratory in T628 and not cited by F704).
