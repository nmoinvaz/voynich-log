# T1820: the targeted decode window (issue #1428)

**Verdict: supported** (under [plan.md](plan.md)). This is a verdict about the build. No manuscript text was decoded.

The window is built: a job list of 440 runs, a runner and a scorer. The scorer puts real Latin at a .929 lexicon share and
decoy readings at about .27.

![Lexicon share of real text against its nulls](share.svg)

## Deciding values

| Id | Check | Value | Bar | Result |
|---|---|---|---|---|
| P1 | Generator wrapper rebuilds the stock Latin cipher | byte-identical | byte-identical | pass |
| P2 | Timm jar rebuilds the shipped text | identical | identical | pass |
| P3 | Tune plaintext share against Latin passage share | .9287 and .9291, differ .0005 | at most .05 | pass |
| N1 | Tune plaintext with letters shuffled | .139 against .929 | lower by more than .05 | pass |
| N2 | Dry-run Timm outputs, keys `one` and `two` | .278 and .270 against .929 | lower | pass |
| C1 | 10 dry-run jobs run and score | 10 of 10, exit 0 | all exit 0 | pass |
| C2 | Two builds, hash seeds 0 to 4 | `jobs.csv`, `reserved.csv` and 480 hashes identical | byte-identical | pass |

## The window

440 runs, 6,720 restarts, 44 shards, **351.7 estimated CPU hours**. The issue expected a few hours on the fleet.
That holds only with about 70 cores or more.

| Kind | Runs | Restarts each | Estimated CPU hours |
|---|---:|---:|---:|
| `manuscript` | 120 | 24 | 150.9 |
| `control`, clean and noisy | 80 | 24 | 100.2 |
| `shuffle` decoy | 120 | 8 | 50.3 |
| `timm` decoy | 120 | 8 | 50.3 |

The plan added two things to the issue's rule, and they cost about 98 of the 351.7 hours:

| Plan's addition | Why | Extra CPU hours |
|---|---|---:|
| Decoys for each text, not only for each model, key and part | a transform that merges glyphs raises the joint by itself | 67 |
| Controls at both part sizes | each cell gets a control of its own size | 31 |

Dropping either is a choice to make before launch.

Part A has 8,414 words and part B 18,746. A noisy control differs from its part by up to 1.5%, since the noise
moves word cuts.

The draw reserves 20 folios ([reserved.csv](reserved.csv)). It takes 20% of folios, not of words: 19.9% of part A's
words and 12.7% of part B's. Three of the 20 folios hold no word of either part.

| File | Content |
|---|---|
| [jobs.csv](jobs.csv) | every run with its shard and estimate |
| [problems.sha256](problems.sha256) | hashes of the 480 problem files |
| `scripts/t1820_window.py` | builds the problems and the job list, runs one shard |
| `scripts/t1820_score.py` | the lexicon scorer |

A machine needs the two solver binaries, `dl/` and the 738 MB of problem files, copied or rebuilt with the
`window` step. Check them with `shasum -a 256 -c problems.sha256` from the problem folder, then run:

```sh
PYTHONHASHSEED=0 python3.14 -B -s scripts/t1820_window.py run --shard N \
    --dl ~/Source/voynich-log/dl --gibbs1 .../gibbs_t1801 --gibbs2 .../gibbs_t1818
```

`t1820_run.sh run-check` ran this phase on two development-text jobs ([runcheck.json](runcheck.json)). The key
`one` job repeats the dry run's joint and share exactly.

Each run keeps its best restart and writes `runs/<run_id>.json` under the data folder, with the joint per unit, the
lexicon share and, for a control, the accuracy. A finished run is skipped, so a shard can be restarted. The data
folder holds Bible and manuscript words, so it stays out of git.

Reading a finished run:

* The window has no rule yet for what counts as a reading in a cell. The issue did not ask for one. It should be
  fixed before any shard is launched.
* Joint per unit compares only runs of one letter model and key.

## Limits of the reader

This check was added after the plan and is not part of the verdict. A report was written from the dry control's true
units and read back by the window's scorer ([roundtrip.json](roundtrip.json)).

| Words | Count |
|---|---:|
| All | 18,746 |
| Expressible, all read back exactly | 18,354 |
| True reading writes three letters, which the solver cannot | 310 |
| Same word parsed a second way elsewhere | 82 |

The solver reads a word as one or two letters and gives each word type one parse. With the other words filled
arbitrarily, a perfect key on this control reads 96.2% of units and scores a .860 share, not .929. A cell's control
should be judged against that ceiling.

## CPU estimate

The rates in `jobs.csv` are chosen, not measured: 284 s per 23,000 words per restart for key `one`, 1.25 times that
for `two`. The dry run does not fix them. It used 293 CPU seconds in all for 20 restarts at 50 sweeps on a loaded
Mac. Time one full restart on a fleet machine before relying on the shard sizes.

The control for key `two` has one letter per sign. It measures the power lost to the second stage, not the power to
find shared signs. T1818 ended control-failed on those.

## What went wrong

1. **The plan's word cuts.** The first plan said words are cut at every space, which contradicted the loader it
   named. It was corrected in c2f02bd2, before any value: words are cut at `all` and `end` spaces only.
2. **The first scorer segmented line by line.** The plan says the letter stream. Cipher lines split plaintext words.
   The bar did not change and the verdict on P3 is the same under both readings.

   | P3 reading | Tune | Passage | Differ |
   |---|---:|---:|---:|
   | Line by line (first run, wrong) | .573 | .581 | .0076 |
   | Letter stream (plan) | .9287 | .9291 | .0005 |

3. **The first dry run exited 1.** The runner treated the problem file's settings section as one line, and
   `gibbs_t1801` refused `bad token "5.0"`. It was fixed and the dry run repeated with exit 0.
4. **The first Timm and binary builds ran as typed loops.** `t1820_run.sh` now records those steps.

## Commands

Run from the worktree. `S` is a scratch folder outside the repo. Input data is under `~/Source/voynich-log/dl`.

| Command | What it does | Exit |
|---|---|---:|
| `sh scripts/t1820_run.sh binaries S` | builds `gibbs_t1801`, `gibbs_t1818` | 0 |
| `sh scripts/t1820_run.sh timm S` | 2,400-line Timm text | 0 |
| `sh scripts/t1820_run.sh positive S` | P1 to P3 | 0 |
| `sh scripts/t1820_run.sh dry S` | the 10 dry-run jobs (first try exit 1, see above) | 0 |
| `sh scripts/t1820_run.sh negative S` | N1, N2 | 0 |
| `sh scripts/t1820_run.sh window S` | problems, `jobs.csv`, `reserved.csv`, `problems.sha256` | 0 |
| `sh scripts/t1820_run.sh again-window S` | second build, hash seeds 1 to 4, compared | 0 |
| `sh scripts/t1820_run.sh again-checks S` | every check again, compared | 0 |
| `python3.14 -B -s scripts/t1820_roundtrip.py ~/Source/voynich-log/dl` | the reader round trip | 0 |
| `sh scripts/t1820_run.sh run-check S` | the `run` phase on two dry-run jobs | 0 |
| `python3.14 -B -s scripts/t1820_graph.py` | `share.svg` | 0 |

The repeat of every check also gave the same `positive.json`, `negative.json`, `dry.csv` and `roundtrip.json` under
hash seeds 0 to 4. Python 3.14, standard library only, at `nice -n 10`.
