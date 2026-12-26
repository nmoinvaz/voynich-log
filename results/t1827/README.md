# T1827: staging the decode window and timing its restarts (issue #1435)

**Verdict: supported** (under [plan.md](plan.md)). All 480 problem files match on five machines, both solvers build
there, and both timed restarts return the Mac's joints. No manuscript job ran and nothing was decoded.

The launch is not yet a single command. `run` also needs inputs and a Python version that were not staged (see
[Before a launch](#before-a-launch)).

![CPU seconds of one restart per machine](rates.svg)

## Deciding values

| Id | Check | Value | Bar | Result |
|---|---|---|---|---|
| P1 | Mac binaries rerun T1820's two dry-run `control` jobs | -152813.4899323373 and -152089.67706040302 | equal `dry.csv` | pass |
| N1 | Hash check of a file with one byte changed | exit 1, file named | nonzero, names the file | pass |
| N2 | Joint of restart 1 against restart 0 | unequal for both keys | reports unequal | pass |
| C1 | Both binaries build | 5 of 5 machines | exit 0 | pass |
| C2 | Staged problem files match their hashes | 480 of 480, 480 files, on 5 of 5 | exit 0, all 480 | pass |
| C3 | Timed restart `joint` against the Mac's | 10 of 10 equal | equal as printed | pass |
| C4 | No manuscript job started | none on 5 machines and the Mac | none | pass |

The joints are -150369.67115064678 (key `one`) and -149641.6600916312 (key `two`). The whole reports are also
byte-identical to the Mac's on all five machines.

## Rates

CPU seconds for one restart on 18,746 words. The change is against the rate T1820 assumed.

| Machine | Threads | Load | Key `one` | Change | Key `two` | Change |
|---|---:|---:|---:|---:|---:|---:|
| T1820 assumed | | | 231.5 | | 289.3 | |
| `voynich-sprite1` | 8 | 0.01 | 176.3 | -23.9% | 177.5 | -38.7% |
| `voynich-sprite2` | 8 | 0.16 | 152.9 | -33.9% | 172.7 | -40.3% |
| `voynich-sprite3` | 8 | 0.59 | 188.2 | -18.7% | 214.2 | -26.0% |
| `voynich-sprite4` | 8 | 0.34 | 168.5 | -27.2% | 190.9 | -34.0% |
| `dh370-fedora` | 12 | 28.04 | 331.4 | +43.1% | 384.4 | +32.9% |

## Shard plan

| Machine | Free cores | Shards | Runs | CPU hours | Wall hours | Idle: shards | Idle: runs | Idle: wall hours |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| `voynich-sprite1` | 8 | 4 | 116 | 63.86 | 7.98 | 4 | 97 | 6.53 |
| `voynich-sprite2` | 8 | 4 | 131 | 64.25 | 8.03 | 4 | 104 | 6.56 |
| `voynich-sprite3` | 7 | 3 | 77 | 48.01 | 8.02 | 4 | 83 | 6.53 |
| `voynich-sprite4` | 8 | 4 | 116 | 64.04 | 8.05 | 4 | 96 | 6.56 |
| `dh370-fedora` | 0 | 0 | 0 | 0 | | 5 | 60 | 6.48 |

| Plan | Shards | CPU hours | Against T1820's 351.68 | Longest wall hours |
|---|---:|---:|---:|---:|
| `jobs.csv`, measured free cores | 15 | 240.16 | -31.7% | 8.05 |
| every machine idle | 21 | 273.78 | -22.2% | 6.56 |

The idle plan has more CPU hours because it uses `dh370-fedora`, the slowest rate. It has no job list of its own:
`jobs.csv` holds the measured plan.

## How far the wall times hold

* One timing per machine and key, with one solver running. A full sprite runs 8 restarts at once, and `dh370-fedora`
  would run 10 on 6 cores. That was not measured, so the wall times may be low.
* Cost is taken as linear in words and alike for every letter model, text and decoy.
* `dh370-fedora` was timed at load 28.04 on 12 threads. Its rate is a loaded one, and it got no shard.
* `voynich-sprite3` had load 0.59 just after staging. It rounds to 1 busy core, which costs the machine a shard.
* A shard runs 6.5 to 8 hours. A sprite suspends processes with no open session and can restart, so each shard there
  needs a hold. The runner skips finished runs, so a restart loses only the runs in flight.
* T1821 (issue #1429) is still open. If it changes the job list, rerun `t1827_shards.py`.

## Before a launch

Staged in `~/t1827` on each machine: the problem files and both binaries. The `run` step also needs these, listed in
[needs.csv](needs.csv). The plan's rule does not cover them.

| Missing | Size |
|---|---|
| Letter model inputs from `dl/` | 125 files, 67.0 MB |
| Repository scripts | 89 files, 0.6 MB |
| `python3.14` | sprites have 3.13.17, `dh370-fedora` has 3.15.2 |

With those in place, one command starts one shard:

```sh
PYTHONHASHSEED=0 python3.14 -B -s scripts/t1820_window.py run --shard N --results results/t1827 \
    --data ~/t1827 --dl DL --gibbs1 ~/t1827/bin/gibbs_t1801 --gibbs2 ~/t1827/bin/gibbs_t1818
```

`shards.csv` names each machine's shard numbers.

## What went wrong

* The plan's first C4 bar asked for no solver process on the Mac. T1821 runs development solves there, so it could
  not hold. It was amended before any value (09d96fde).
* The `pull` step of `t1827_stage.sh` had a missing space. Its first run exited 127 before copying anything. It was
  fixed and rerun.

## Commands

Solvers, builds and staging ran at `nice -n 10`. `<rsh>` is the sprite remote shell. `M` is the five machines.

| Command | Exit |
|---|---:|
| `python3.14 -B -s scripts/t1827_checks.py build` | 0 |
| `python3.14 -B -s scripts/t1827_checks.py controls` | 0 |
| `SPRITE_RSH=<rsh> sh scripts/t1827_stage.sh all voynich-sprite1 voynich-sprite2 voynich-sprite3` | 0 |
| `SPRITE_RSH=<rsh> sh scripts/t1827_stage.sh all dh370-fedora voynich-sprite4` | 0 |
| `sh scripts/t1827_stage.sh time M` | 0 |
| `python3.14 -B -s scripts/t1827_checks.py reference` | 0 |
| `SPRITE_RSH=<rsh> sh scripts/t1827_stage.sh wait M` | 0 |
| `SPRITE_RSH=<rsh> sh scripts/t1827_stage.sh pull M`, first run | 127 |
| `SPRITE_RSH=<rsh> sh scripts/t1827_stage.sh pull M` | 0 |
| `python3.14 -B -s scripts/t1827_checks.py mac` | 0 |
| `sh scripts/t1827_repeat.sh` | 0 |
| `PYTHONHASHSEED=0 python3.14 -B -s scripts/t1827_needs.py` | 0 |
| `python3.14 -B -s scripts/t1827_summary.py` | 0 |

`t1827_repeat.sh` runs `compare`, the shard planner and the graph, then runs them again under `PYTHONHASHSEED` 0 to 4.
All 7 output files were byte-identical each time. The timings were taken once.

## Files

| File | Content |
|---|---|
| `rates.csv` | CPU and wall seconds, joint and report hash per machine and key |
| `machines.csv` | threads, load, compiler, binary hashes and hash check per machine |
| `checks.json`, `controls.json` | the checks, the controls and the verdict |
| `jobs.csv` | the window's 440 runs with their new shards and machines |
| `shards.csv`, `shards_idle.csv` | one row per machine |

The raw records are in `dl/t1827_stage/` on the coordinator's Mac, outside git, since the reports hold control words.
