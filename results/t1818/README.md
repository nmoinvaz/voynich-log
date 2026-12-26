## T1818: control-failed. The two-letter key finds the four shared pairs but not .80 of their tokens

**Verdict under [plan.md](plan.md): control-failed** (issue #1426). The positive control reads shared-sign letters at .7440 (bar .80) and all letters at .9698 (bar .98). Seeds 7 to 9 did not run, so checks 2 to 4 have no value and the hypothesis is not judged.

Stage 2 does give the four shared units their true pairs (a/u, r/n, i/e, s/t) and no other unit a second letter. Shared-sign letters rise from .5328 to .7440.

![letters recovered on each shared unit](t1818.svg)

### Deciding values

| Control or check | Value | Bar | Result |
|---|---:|---:|---|
| Check 1: two-letter units off, (a) blind restart 24 against T1814's report | byte-identical | byte-identical | pass |
| Positive: (c) true splits, shared-sign letters | .7440 | >= .80 | **fail** |
| Positive: all letters | .9698 | >= .98 | **fail** |
| Negative: (a) true splits, two-letter units | 0 | <= 2 | pass |
| Recount: relative joint difference | 1.8e-14 | <= 1e-6 | pass |
| Check 2: (c) true splits, seeds 7 to 9 | not run | shared > .5328, all >= .945 | - |
| Check 3: (a) blind, seeds 7 to 9 | not run | <= 2 units, letters >= .99 | - |
| Check 4: (c) blind, seeds 7 to 9 | not run | reported | - |

The positive control is stage 2 alone, started from T1801's one-letter `reference` state. It is one run of 100 annealing and 100 temperature 1 sweeps. It is not a blind solve.

### Where the plan was wrong

**The positive control's bar was set too high.** The plan took .80 from T1814's recommended task. The issue's own bar for check 2 is only > .5328 with all letters >= .945.

| Reading | Positive control state | Verdict |
|---|---|---|
| The plan's bar (used) | .7440 < .80 | control-failed |
| The issue's check 2 bar, had the control used it | .7440 > .5328 and .9698 >= .945 | the control would pass and seeds 7 to 9 would run |

The bar stays as committed. The second row is not a result of check 2: it comes from a truth-started state.

### Why .80 is out of reach (post hoc, decides nothing)

[diag.json](diag.json), from `scripts/t1818_diag.py`.

| Shared unit | Tokens | One letter | Stage 2 | Trigram oracle |
|---|---:|---:|---:|---:|
| i / e | 1040 | .5356 | .7240 | .7356 |
| a / u | 777 | .5637 | .7426 | .7632 |
| s / t | 656 | .5046 | .7409 | .7393 |
| r / n | 609 | .5189 | .7833 | .7849 |
| all four | 3082 | .5328 | .7440 | .7531 |

- **Oracle:** each token takes the better of its two true letters under the trigram model, with every other letter true. It reads .7531, so .80 is above what this letter model resolves token by token.
- **Not a search miss by joint.** The true two-letter state scores -145,819.0. The state stage 2 found scores -144,499.4, 1,319.6 nats higher.
- **The all-letters bar** of .98 fails with it: the shared tokens are 3,082 of 34,720.

### Build

`gibbs_t1818/` is `gibbs_t1801/` plus `src/two.rs`, a second stage that runs after the unchanged one-letter solve. Word splits stay as the first stage left them. The penalty is 100 nats and was not tuned. Stage 2 kept its starting schedule (T0 3, 100 and 100 sweeps): no tuning run was made.

### Commands

From the worktree root. `<scratch>` holds training text and raw reports and stays outside the repo.

| Step | Command | Exit |
|---|---|---:|
| Build | `nice -n 10 cargo build --release -j 2` in `gibbs_t1818/` | 0 |
| Problem hashes, `PYTHONHASHSEED` 0 to 4 | `sh scripts/t1818_hash.sh <scratch>` | 0 |
| Controls | `sh scripts/t1818_run.sh <scratch> control` | 3 (positive control failed) |
| Controls again | `sh scripts/t1818_run.sh <scratch2> control` | 3; `control.json` and the three reports byte-identical |
| Diagnostic, run twice | `python3.14 -B -s scripts/t1818_diag.py <repo> <bibles> <dl> <scratch> results/t1818` | 0, identical |
| Graph, run twice | `python3.14 -B -s scripts/t1818_graph.py` | 0, identical |

`<repo>` is voynich-research, `<bibles>` and `<dl>` are voynich-log's `dl/bible` and `dl`.

### Departures

- **Build output was committed once.** Commit `f5621baa` holds `gibbs_t1818/target/`, whose `.d` files name a home folder. `c52cbab5` removes it. The history was not rewritten. Merge this branch by squash, or from a clean copy, so those files do not reach main.
- **A diagnostic run was stopped** because it recomputed a state for every token. The fixed script gave the values above.
- **`scripts/t1818_run.py` still holds the unrun phases** `tune`, `main` and `score`. They are untested.
- **Graph primitives:** `scripts/data_graphs.py` differs from the skill's current copy and was used unchanged.

### Recommended tasks

- **Score T1818's checks with a reachable control.** Why: the key finds the true pairs, and only the plan's own .80 stopped the scored runs. Acceptance: a new plan whose positive control is the four true pairs found, no other two-letter unit, and shared letters >= .70; then the issue's checks 2 to 4 on fresh seeds 10 to 12, which fail if (c) true reads <= .5328 or (a) blind gains over 2 two-letter units. Depends on T1818.
- **A stronger letter model for two-letter signs.** Why: the trigram oracle stops at .7531. Acceptance: a longer-context model's oracle reads the four shared units at .85 or more on the same text, or the trigram limit stands. Depends on T1818.
