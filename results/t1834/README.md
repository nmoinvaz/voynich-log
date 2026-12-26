# T1834: fewer tables and more joined words

Issue #1442. Plan: [plan.md](plan.md).

**Verdict: control-failed.** The positive control asks for T535's committed values exactly, and the drift rho differs in
the fifth decimal. No fit or held-out text was generated, so there is no chosen cell and no comparison with T535.

## Deciding values

| Control | Bar | Value | Result |
|---|---|---|---|
| 1. B 610 lines and layout | byte-identical to `results/t535` | identical | pass |
| 1. Text values other than `t448` (15 fields) | equal | equal | pass |
| 1. Text `t448` drift rho | 0.062235106137707 | 0.062268973339881 | **fail** |
| 1. Voynich B values other than `t448` (5 fields) | equal | equal | pass |
| 1. Voynich B `t448` drift rho | 0.254535202839214 | 0.254570567117596 | **fail** |
| 2. Reader with a wrong key | under 50% | 10.5% | pass |
| 3. Set order (`PYTHONHASHSEED` 1 to 4) | byte-identical | not run | - |

The other 11 traits, the drift p values and the four missed traits (word-pair MI, near, drift, types) are equal.

## Cause

Commit 7977b73d, "Sum page distances in a fixed order" (2026-12-24), changed `js()` in `scripts/t156_161.py` to sum over
sorted keys. It came after T535's values and after their replay (T970, #573), and it moves drift rho by under .0001.

With the earlier `js()` put back in memory, every file, field and Voynich value is equal
([control_oldjs.json](control_oldjs.json)). That is a diagnosis. It does not stand in for the control.

## What the plan got wrong

It assumed `results/t535/t535.json` still reproduces exactly on current main. It does not, for any script that computes
drift. Two readings:

- **As written:** control-failed. This is the reading taken here.
- **As a test of the harness:** the harness is T535's, since its texts are byte-identical and every value matches under
  the code T535 ran. The only gap is a later one-line change to a shared script.

The drift trait is scored as a yes or no (rho at least .1 and p under .01), and neither value is near .1 in B.

## Commands

Run from the worktree root. WORK is a folder outside the repository. Python 3.14.5, one process at `nice -n 10`.

| Command | Exit | Output |
|---|---:|---|
| `sh scripts/t1834_run.sh WORK results/t1834 control` | 1 | [control.json](control.json) |
| the same, again | 1 | `control.json` byte-identical |
| `sh scripts/t1834_run.sh WORK results/t1834 oldjs` | 0 | [control_oldjs.json](control_oldjs.json) |
| the same, again | 0 | `control_oldjs.json` byte-identical |

No graph: there is no grid to show.
