# T1827 plan (issue #1435)

Stage the T1820 window on the machines that will run it, time one full restart of each key on each, and rewrite the
shard plan. Build and timing only: no manuscript, shuffle or Timm job runs, and nothing is decoded. Written before
any value it judges. Steps the issue leaves open are chosen here and marked "chosen".

## Machines

| Machine | Role | Core cap |
|---|---|---:|
| `voynich-sprite1` to `voynich-sprite4` | run the window | 8 |
| `dh370-fedora` | runs the window | 10 |
| the coordinator's Mac | reference for the joints, not in the shard plan | 2 |

## Staging (`scripts/t1827_stage.sh`)

* Files: the 480 files of `dl/t1820_window/problems` (738 MB), copied with `rsync` to `~/t1827/problems` on each
  machine. Sprites are reached through the sprite remote shell. The folder holds Bible and manuscript words, so it
  stays out of git.
* Source: `gibbs_t1801` and `gibbs_t1818` as on `origin/main` at 4025bf20, built on each machine with
  `cargo build --release --locked -j2` at `nice -n 10`.
* Hashes: `shasum -a 256 -c problems.sha256` in the problem folder, against `results/t1820/problems.sha256`.
  `dh370-fedora` has no `shasum`, so it uses `sha256sum -c`, which reads the same file (chosen).

## The timed job (`scripts/t1827_timing.sh`)

* Problem (chosen): `latin-control-B`, a planted control of 18,746 words, the window's largest size. Both keys read it.
* Restart 0 of each key at the window's schedule: 1,000 sweeps, T0 5, hold 200, greedy 50, 10 swaps, and for key
  `two` the stage 2 settings `100 3 100 100 50`. The seed is `restart_seed("latin-control-B", 3, 0)`.
* One process at a time, key `one` then key `two`, at `nice -n 10`. CPU seconds are user plus system time of the
  solver. Wall time, core count and 1-minute load at the start are recorded too.
* One timed job per machine, run once. The timings are measurements and are not repeated.
* Reference (chosen): the Mac runs the same restarts through the window's own `t1820_window.solve`, with binaries
  built from the same source.

## Controls, run and committed first

| Id | Kind | Check | Bar |
|---|---|---|---|
| P1 | positive | Mac-built binaries, fed by the timing script, rerun T1820's two dry-run `control` jobs (50 sweeps, restarts 0 and 1, best joint) | both joints equal `results/t1820/dry.csv` |
| N1 | negative | The hash check on a copy of one problem file with one byte changed | exits nonzero and names the file |
| N2 | negative | The joint comparison on restart 1 against restart 0 of each P1 job | reports them unequal |

## Checks

| Id | Check, per machine | Bar |
|---|---|---|
| C1 | Both binaries build | exit 0 |
| C2 | Hash check of the staged folder | exit 0, 480 files match, the folder holds 480 files |
| C3 | Each timed restart's `joint` against the Mac's, for both keys | equal as printed |
| C4 | No manuscript job has started, on the five machines and the Mac | see below |

Whether the whole reports are byte-identical is recorded beside C3 and does not decide.

C4's bar (amended before any value). On the five machines: no solver or `t1820_window.py` process before the timing,
no `runs` folder under `~/t1827`, and no solver output there but the two `latin-control-B` restarts. On the Mac: no
`runs` folder under `dl/t1820_window` and no `t1820_window.py run` process. T1821 runs development solves on the Mac,
so a solver process there is expected and not counted.

## Shard plan (`scripts/t1827_shards.py`)

Not judged. All chosen here.

* Rate per machine and key: measured CPU seconds / 18,746 words, per restart.
* A run costs `restarts x words x rate` on a machine. This takes cost as linear in words and alike for every letter
  model, text and decoy. One timing per machine cannot test that.
* Free cores: the machine's core count minus its 1-minute load at the start of the timing, rounded, at least 0 and at
  most the cap above.
* The window's runner solves 2 restarts at a time, so a machine takes `free cores // 2` shards at once. Each such
  slot is one shard, so one command starts it.
* The 440 runs of `results/t1820/jobs.csv` are placed longest first into the shard that would finish them earliest.
  A shard's wall time is its CPU seconds / 2. A machine's wall time is that of its longest shard.
* Outputs: `jobs.csv` (the window's list with the new shards, read by `t1820_window.py run --results
  results/t1827`), `shards.csv` (one row per machine), and `shards_idle.csv`, the same with every machine at its
  cap, since load changes before a launch.

## Decision rule

A machine passes when C1, C2 and C3 hold on it.

* **control-failed:** P1, N1 or N2 fails. Nothing after it is judged.
* **supported:** all five machines pass and C4 holds.
* **mixed:** C4 holds, at least one machine passes and at least one fails a check.
* **refuted:** no machine passes, or C4 fails.
* **undecided (abstain):** a check cannot be computed, such as an unreachable machine or a killed run, and none
  fails. A transport failure or a sprite restart may be retried once, and is reported. A wrong value in the code is a
  bug: stop and report.

No bar changes after a value is seen. `t1827_checks.py` and `t1827_shards.py` are run twice, the second time under
`PYTHONHASHSEED` 0 to 4, and must write byte-identical files.
