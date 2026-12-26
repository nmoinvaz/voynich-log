# T1828: one command per sprite for the decode window (issue #1436)

**Verdict: supported** (under [plan.md](plan.md)). The positive control, the four negative controls and all seven
checks pass on voynich-sprite1 to 4. No manuscript, shuffle or Timm run started and nothing was decoded.

A dropped sprite was simulated by killing its shards. No sprite really restarted or suspended during a check.

## Use

**Do not start the window before T1821 (#1429) is done.** The launch command below runs the manuscript.

```sh
SPRITE_RSH=<rsh> sh scripts/t1828_kit.sh voynich-sprite1 voynich-sprite2 voynich-sprite3 voynich-sprite4
sh scripts/t1828_launch.sh voynich-sprite1                    # start or resume this sprite's shards
sh scripts/t1828_launch.sh voynich-sprite1 --status           # runs done and left, per shard
sh scripts/t1828_launch.sh voynich-sprite1 --stop             # stop the keeper and the shards
SPRITE_RSH=<rsh> sh scripts/t1828_collect.sh voynich-sprite1  # finished runs to dl/t1828_runs/
```

* The kit is done for all four sprites. Each launch is one command.
* `--only control` runs a kind by itself. `--dry` uses the check settings, in `~/t1828/dry`.
* The launch also starts a keeper on this Mac, which restarts stopped shards. `--no-keeper` turns it off.
* If T1821 changes the job list or the runner, set `COMMIT` in `t1828_fleet.py`, run
  `t1828_fleet.py manifest`, then the kit again.

## Controls (on the Mac)

| Id | Check | Value | Bar | Result |
|---|---|---|---|---|
| P1 | dry `control-latin-one-B`: joint, share, accuracy | -152813.4899323373, 0.2738046587658357, 0.032063197026022304 | equal `dry.csv` | pass |
| P1 | dry `control-latin-two-B`: joint, share, accuracy | -152089.67706040302, 0.2751664313092596, 0.023734629682585072 | equal `dry.csv` | pass |
| P1 | second run of both | byte-identical | byte-identical | pass |
| N1 | one byte changed in a listed file | exit 1, file named (unchanged copy: exit 0) | nonzero, names the file | pass |
| N2 | finished `.json` cut in half | moved aside, recomputed, same joint | same joint | pass |
| N3 | finished `.json` moved away | read as computed (untouched: read as skipped) | sees a new computation | pass |
| N4 | `--only control` over every shard | 80 of 440 rows, kind `control` only | no other kind | pass |

## Checks (on each sprite)

| Id | Check | Bar | sprite1 | sprite2 | sprite3 | sprite4 | Result |
|---|---|---|---:|---:|---:|---:|---|
| C1 | manifest files matching | 4580 | 4580 | 4580 | 4580 | 4580 | pass |
| C1 | problem files matching | 480 | 480 | 480 | 480 | 480 | pass |
| C1 | solver binaries matching | 2 | 2 | 2 | 2 | 2 | pass |
| C2 | finished at the kill, then skipped with hash and mtime kept | all | 1 of 1 | 1 of 1 | 1 of 1 | 1 of 1 | pass |
| C3 | unfinished shards the keeper restarted | all | 4 of 4 | 4 of 4 | 3 of 3 | 4 of 4 | pass |
| C4 | first finished run against the Mac: joint, joints, share, accuracy | equal | equal | equal | equal | equal | pass |
| C5 | collected files matching the sprite's sha256 | all | 40 of 40 | 44 of 44 | 32 of 32 | 44 of 44 | pass |
| C6 | runs left in the window, against `shards.csv` | equal | 116 of 116 | 131 of 131 | 77 of 77 | 116 of 116 | pass |
| C7 | dry control runs finished; other kinds started; processes left | all; 0; 0 | 20; 0; 0 | 22; 0; 0 | 16; 0; 0 | 22; 0; 0 | pass |

All 80 control runs finished at the dry settings, so every letter model's scorer loads on a sprite. A shard's
Python process peaked at 546 MB. The solvers' memory was not measured.

## What the checks do not cover

* **A real sprite restart or suspension.** The kill was `SIGKILL`. The keeper ran for a few minutes with 30 s
  holds. Its default 300 s hold over many hours is untested.
* **A window run.** Without `--dry` a shard was started only on the Mac, with its run already finished: it linked the
  problem folder, listed the 24-restart job and skipped it. This was outside the plan.
* **The Mac.** The keeper runs here. If the Mac sleeps it pauses, and after a reboot it is gone. Run the launch
  command again; it resumes.
* **Lost work.** A run has no checkpoint. A restart loses the runs in flight, up to about 43 minutes per shard at
  T1827's rates.
* **Installing python3.14.** Every sprite already had it, so the `uv` branch never ran.

## What was wrong

* T1827 reported that the sprites have Python 3.13.17. That is `python3`. `/usr/bin/python3.14` (3.14.4) is there
  too.
* The plan's first commit held a wrong full hash for the named commit. It was corrected before any value
  (0bd01c34).

## Commands

Local processes ran at `nice -n 10`. `<rsh>` is the sprite remote shell, `<scratch>` a folder outside the repository
and `<bin>` the Mac builds of both solvers.

| Command | Exit |
|---|---:|
| `cargo build --release --locked` for `gibbs_t1801` and `gibbs_t1818` | 0 |
| `python3.14 -B -s scripts/t1828_fleet.py manifest` | 0 |
| `python3.14 -B -s scripts/t1828_checks.py controls <scratch> <bin>`, twice | 0 |
| `SPRITE_RSH=<rsh> python3.14 -B -s scripts/t1828_checks.py sprite voynich-sprite1 voynich-sprite2` | 0 |
| `SPRITE_RSH=<rsh> python3.14 -B -s scripts/t1828_checks.py sprite voynich-sprite3 voynich-sprite4` | 0 |
| `python3.14 -B -s scripts/t1828_checks.py match <scratch> <bin> voynich-sprite1` to `4` | 0 |
| `python3.14 -B -s scripts/t1828_checks.py summary`, then under `PYTHONHASHSEED` 0 to 4 | 0 |

The second controls run left `controls.json` unchanged. `checks.json` was byte-identical under all five seeds. The
sprite checks themselves ran once each.

## Files

| File | Content |
|---|---|
| `controls.json`, `checks.json` | every deciding value and the verdict |
| `manifest.sha256` | what the kit puts on a sprite |
| `scripts/t1828_run.py` | on a sprite: run, status, wait, stop and check |
| `scripts/t1828_fleet.py` and the three `.sh` | on the Mac: manifest, kit, launch, keeper and collect |
| `scripts/t1828_checks.py` | the controls, checks and summary |

The raw records, keeper logs and dry results are in `dl/t1828_runs/` on the coordinator's Mac, outside git. No graph:
every deciding value is pass or fail.
