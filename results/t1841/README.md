# T1841: a decipherer that treats word spaces as uncertain

**Made** (build only). `gibbs_t1841` and `scripts/t1841_space.py` read T1806's noisy copy of a development cipher at
.839 of letters, where `gibbs_t1818` with the window's problems found no reading in 8 restarts (.164). The clean copy
reads .914 against .885. The window's controls were not run. Plan and design: [plan.md](plan.md).

## Development runs

The development cipher is made the way T1820 made its controls (T1806's generator, `scripts/t1806_bench.py` `make`),
from the Latin Bible's opening passage, which the Latin training text and every control leave out, with seed 1841. Its
first 8,414 words (Currier A's fit part) were solved clean and with T1806's space moves under the name `t1841-dev`. Each
arm ran 8 restarts with the window's schedule and restart seeds; the restart with the highest joint is the reading.

| solver and builder | clean, best by joint | clean, of 8 at .80 | noisy, best by joint | noisy, of 8 at .80 | seconds per restart, clean / noisy |
|---|---:|---:|---:|---:|---|
| gibbs_t1818, window problems | .885 | 3 | .164 | 0 | 38 / 120 |
| gibbs_t1841, builder 1 (cuts, lone halves) | .913 | 4 | .792 | 0 | 84 / 205 |
| gibbs_t1841, builder 2 (builder 3 with loose cuts) | .921 | 2 | .259 | 0 | 184 / 399 |
| **gibbs_t1841, builder 3 (builder 1 with pair tokens)** | **.914** | **3** | **.839** | **2** | 108 / 195 |

Builder 1's noisy reading broke down by what the space moves did to each true word:

| true words | share of letters | read right | letters lost |
|---|---:|---:|---:|
| kept whole | .800 | .887 | .090 |
| run into a neighbor | .136 | .567 | .059 |
| split by a space | .064 | .077 | .059 |

Of the 528 split words, 444 fell into exactly two written words, and the joined form of 376 of these occurs as a written
word elsewhere: pair tokens cover them. Of the 470 written words that join exactly two true words, both halves occur as
written words in 325, one in 124, neither in 21.

On the T580 tune cipher (T1810's material) neither solver converged on the noisy copy in 8 restarts (.134 and .294 best
by joint), while builder 1 lifted the clean reading from .883 to .920. That cipher is harder than the window's controls:
gibbs_t1818 read the window's noisy controls at .63 to .73 with 24 restarts.

Per-restart rows: `dev/*.runs.csv`; summaries: `dev/*.summary.json`; problem sizes: `dev/*rebuild*.jsonl`.

## Checks

| Check | Result |
|---|---|
| `cargo test --release` in `gibbs_t1841`: the sampler matches the enumerated posterior, on T1801's tiny problem and on one with repeated units, two units of one role and per-split priors | pass, total variation under .01 |
| the same test with the shared-letter count broken | fails, total variation .248 |
| `gibbs_t1841` and `gibbs_t1818`, `solve` and `two 3 3 20 5 5`, 40-sweep schedule, on `latin-control-B-noisy`, `czech-asis-B`, `herbal-asis-A-timm` | 6 of 6 reports byte-identical |
| the builder with one-word splits only reproduces the `U`, `Y` and `W` sections of `latin-control-B-noisy`, `czech-asis-A`, `greek-asis-B-timm` | 3 of 3 |
| the window-cipher development runs rebuild the old problems byte-identically | 3 of 3 runs |

## Limits

* One development cipher, one size (8,414 words) and 8 restarts per arm; 2 or 3 of 8 restarts converge, so the best of
  8 varies with the seeds.
* The pair tokens and the cut filter need the joined form or both halves to occur as written words; a rare word split
  or joined is still lost.
* gibbs_t1841 takes 1.6 to 2.8 times as long as gibbs_t1818 per restart on these problems.
* A cell reaching confirmation would need `scripts/t1821_apply.py` to read rebuilt problems; it reads the window's.

## Commands

Run from the repo root on a MacBook Air M5 at `nice -n 10`, Python 3.14. `DL` is `~/Source/voynich-log/dl`.

| Command | Exit |
|---|---:|
| `cargo build --release` and `cargo test --release` in `gibbs_t1841` | 0 |
| `PYTHONHASHSEED=0 python3.14 -B -s scripts/t1841_dev.py DL DL/t1841_dev .../gibbs_t1818 gibbs_t1841/target/release/gibbs_t1841 8 2 tune` (builder 1, 7d7108ad) | 0 |
| the same with `DL/t1841_dev_window ... 8 2 window ~/Source/voynich-research` (builder 1) | 0 |
| the same into `DL/t1841_dev_window2` (builder 2) and `DL/t1841_dev_window3` (builder 3), each seeded with the first folder's gibbs_t1818 reports | 0 |
