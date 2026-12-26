# T1810: forecast runs for held-out decoding with the Gibbs decipherer (issue #1418)

**Verdict: none. This is a build task.** It wrote [../t1810_forecast.md](../t1810_forecast.md). The gate dry run passes on
both tune ciphers. The plan's margin rule finds that joint per unit does not separate a reading from a decoy.

Plan: [plan.md](plan.md), pushed before any run. No bar was changed. The controls were committed and pushed before any arm
ran, and the clean and noisy rates before any gate restart ran. No benchmark target and no manuscript text was read.

## Controls

| # | Control | Value | Bar | Result |
|---:|---|---|---|---|
| P1 | T1801's blind seed 5 restart 0 replayed | state byte-identical; letters .9078, split .9568 | identical; both within 1e-12 | passed |
| P2 | Domain model rebuilt from the fetched corpus | both sha256 equal `results/t1808/models.sha256` | equal | passed |
| P3 | True units scored against the noisy copy's glyphs | letters 1.0, split 1.0 | 1.0 | passed |
| N1 | P1 state with its letters permuted | .0741 | < .15 | passed |

## Deciding values

| Value | Result | Bar | Reading |
|---|---|---|---|
| Success rate, clean | 20 of 48 | none | |
| Success rate, noisy | 3 of 48 | none | sets R |
| R | 47 | cap 96 | |
| Gate, clean: highest-joint of 47 | .906 | >= .5 | passed |
| Gate, noisy: highest-joint of 47 | .651 | >= .5 | passed, on 1 success of 47 |
| Margin needed, joint per unit | -.191 | > 0 to separate | does not separate |
| Weakest effect | .062 | none | |

## Checks

| Check | Result |
|---|---|
| Every restart: letters of the scored guess equal the binary's letters | passed |
| Problem files under `PYTHONHASHSEED` 0 to 4 | identical ([log](log/hashseeds.log)) |
| Second full run, `PYTHONHASHSEED` 1, empty work directory: 4 summary files, 8 states, 286 solver reports | byte-identical ([log](log/rerun.log)) |

## What the plan got wrong

* **The shuffled decoy does not match the noisy copy.** The plan pools clean and noisy successes in the margin but builds
  the shuffle from the clean cipher only. The pooled margin, -.191, is the plan's rule and stands. On the clean cipher
  alone the margin is +.946. A shuffle of the noisy copy was not run.
* **R = 47 is probably too small for the noisy copy.** Its rate rests on 3 successes. The noisy gate then held 1 success
  in 47. Pooled post hoc, 4 of 95 would give R = 70.

## Notes

* The first version of `scripts/t1810_rerun.sh` compared the 4 summary files only. The states' glob did not expand and the
  pipe to `tee` returned 0. The script now sets `pipefail`. It was run again on the second run's outputs, which it did not
  solve again, and every file matched.
* The T1808 corpus was not on this machine. `scripts/t1810_fetch.sh` fetched it, and each file matched its sha256.
  `raw.githubusercontent.com` answered 503 for Celsus, so that file comes through the GitHub API at the same commit.
* `small` is an added arm, stated in the plan: the tune cipher at Timm's word count.
* `gibbs_t1801/` is unchanged, so round 2's outputs replay as before. P1 checks one of them.

## Commands

`<work>` and `<work2>` are empty directories outside the repo. Each holds one solver report per restart.

| Command | Exit |
|---|---:|
| `scripts/t1810_peek.sh` (counts, before the plan) | 0 |
| `scripts/t1810_fetch.sh ~/Source/voynich-log/dl` | 0 |
| `scripts/t1810_hashseeds.sh <work>` | 0 |
| `scripts/t1810_run.sh controls <work>` | 0 |
| `scripts/t1810_run.sh rates <work>` | 0 |
| `scripts/t1810_run.sh rest <work>` | 0 |
| `scripts/t1810_run.sh report <work>` | 0 |
| `python3.14 -B -s scripts/t1810_graph.py` | 0 |
| `scripts/t1810_rerun.sh <work> <work2>` | 0 |

`t1810_run.sh` passes `~/Source/voynich-research`, `~/Source/voynich-log/dl/bible` and `~/Source/voynich-log/dl` to
`t1810_run.py`, at 4 processes and `nice -n 10`.

## Files

| File | Contents |
|---|---|
| `runs.jsonl` | one row per restart, 286 rows |
| `summary.json`, `rates.json` | per-arm values, gate, competitor |
| `states/` | each arm's highest-joint state |
| `controls.json`, `problems.json` | controls, problem file digests |
| `restarts.svg` | letters recovered against joint per unit |
