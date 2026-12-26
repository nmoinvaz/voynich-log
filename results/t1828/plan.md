# T1828 plan: one command per sprite for the decode window (issue #1436)

Written before any value it judges.

## Rule (from the issue)

`scripts/t1828_kit.sh` copies to voynich-sprite1 to 4 the dl files `results/t1827/needs.csv` lists, a checkout of
main's scripts at a named commit, and `python3.14` where missing, and checks each file's hash there.
`scripts/t1828_launch.sh MACHINE` starts that machine's shards from `results/t1827/shards.csv` detached with logs,
skips finished runs, and prints per shard the runs done and left. `scripts/t1828_collect.sh` copies finished run
files back to `dl/t1828_runs/`. On each sprite a dry launch with `--only control` runs one control run to completion
at 2 restarts and 50 sweeps, is killed and relaunched, and the relaunch skips it. Collect brings it back with a
matching hash. No manuscript, shuffle or Timm run starts.

## Units

* Machines: `voynich-sprite1` to `voynich-sprite4`.
* Runs: the rows of `results/t1827/jobs.csv`, filtered by `shard` and, with `--only`, by `kind`.
* Shards per machine: the `shards` column of `results/t1827/shards.csv`.
* Named commit: `b865b1665d9ff5c0e5093cd1374fb97cd54e889a` (origin/main when this task started).
* Loader: `t1820_window.py`'s own `run` function, unchanged. It reads the staged problem files, not the IVTFF files.

## Choices the rule leaves open

* **Checkout.** A sparse, blobless clone of the public repository, detached at the named commit, holding `scripts/`,
  `results/t1820/` and `results/t1827/`. No credential goes to a sprite. `t1828_run.py`, not yet on main, is copied
  into it and hash-checked like the rest.
* **Problem files and solvers.** T1827 put them in `~/t1827`. The kit does not copy them again. It checks the
  problem files against `results/t1820/problems.sha256` and the binaries against T1827's `bins.sha256`.
* **python3.14.** The sprites have `/usr/bin/python3.14`. T1827 read `python3` (3.13.17). The kit installs it with
  `uv` only where `python3.14` is missing. That branch will not be exercised here.
* **Dry settings.** `--dry` gives 2 restarts, 50 sweeps, hold 10, greedy 10 and T1820's dry second stage
  (100, 3, 50, 10, 10). Dry problem files and results live in `~/t1828/dry`, apart from the window's `~/t1828/win`,
  so a dry result never makes a window run look finished.
* **Seeds.** The runner's own: `restart_seed(problem, 3, restart)`, with `PYTHONHASHSEED=0`.
* **Kill.** `SIGKILL` to each shard's process group.
* **Finished run.** Its `.json` parses. A file that does not parse is moved aside and the run is done again. No
  shard starts twice: each holds a file lock.
* **Dropped sprite.** The rule's relaunch is a command someone has to type, and a sprite suspends its processes when
  no session is connected. So the launch command also starts a keeper on the Mac. It keeps an `hc exec` session
  open, restarts stopped shards that have runs left, and gives a shard up after 3 restarts with nothing finished.
  `--no-keeper` turns it off.

## Positive control (first, on the Mac)

* **P1.** `t1828_run.py` in dry mode, on `control-latin-one-B` and `control-latin-two-B`, returns the joints of
  T1820's `control` rows in `results/t1820/dry.csv`, -152813.4899323373 and -152089.67706040302, and the same
  `share` and `accuracy`. Bar: all six values equal as printed. A second run is byte-identical.

## Negative controls (on the Mac)

| Id | Break | Bar |
|---|---|---|
| N1 | one byte changed in a file the manifest lists | the hash check exits nonzero and names the file |
| N2 | a finished `.json` cut in half | the relaunch moves it aside and computes it again, with the same joint |
| N3 | a finished `.json` moved away | the skip test sees a new computation |
| N4 | `--only control` over every shard | no manuscript, shuffle or Timm row is selected |

## Checks (on each sprite)

| Id | Check | Bar |
|---|---|---|
| C1 | kit: every manifest file, problem file and binary | all hashes match, kit exit 0 |
| C2 | dry launch `--only control`, one run finishes, shards killed, relaunched | relaunch logs `skip` for every finished run; its `.json` keeps its hash and mtime |
| C3 | shards killed while the keeper runs | every unfinished shard runs again with no command typed |
| C4 | the first finished dry run against the same run on the Mac | joint, joints, share and accuracy equal |
| C5 | collect | every finished file arrives in `dl/t1828_runs/` with the sprite's sha256 |
| C6 | window status without `--dry`, nothing started | left equals the run count in `shards.csv` for every machine |
| C7 | after all checks | only `control` rows ran; no `.json` in `win/runs`; no process left |

## Decision

* **control-failed:** P1 or a negative control misses its bar. No sprite check is then scored.
* **supported:** C1 to C7 pass on all four sprites.
* **mixed:** they pass on some sprites and not on others.
* **refuted:** a check fails on all four.
* **undecided (abstain):** a sprite cannot be reached or restarts on its own during its checks, so a check there has
  no value.

No manuscript, shuffle or Timm run starts, and nothing is decoded. No graph: every deciding value is pass or fail.
