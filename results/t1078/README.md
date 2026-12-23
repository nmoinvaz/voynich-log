## T1078: replay of T530 on its own committed scripts

Verdict: **supported**. Every number T530's scripts computed reproduces exactly. 63 of 65 files are byte-identical.

- The full replay ran, with no subset: T530's own seeds 590-594, arms t530, r0 and t522, sections A and B.
- No old script was patched. The wrapper only links `results/t1078/t522` to `results/t522`.
- One rounding slip in the F600 text, below. It is not a replay difference.

### Commands

Plan: `plan.md`. Exit codes are also in `steps.log`.

| Command | Exit | Time |
|---|---:|---:|
| `PYTHONHASHSEED=0 python3.14 -P -s -B scripts/t1078_time.py REPO BIBLES WORK DL SCRATCH` | 0 | 3 s |
| `scripts/t1078_run.sh WORK`, step `t530_edge_revisions.py REPO BIBLES WORK DL OUT` (`-P -s -B`) | 0 | 53 s |
| same wrapper, `python3.14 -I -B scripts/t530_report.py OUT` | 0 | < 1 s |
| same wrapper, `python3.14 -I -B scripts/t530_graph.py OUT` | 0 | < 1 s |
| `git archive 90fda9a results/t530 \| tar -x -C OLD`, then `python3.14 -I -B scripts/t1078_compare.py OLD/results/t530` | 0 | < 1 s |

REPO is `~/Source/voynich-research` (816e49d), BIBLES `~/Source/voynich-log/dl/bible`, DL `~/Source/voynich-log/dl`, OUT `results/t1078/replay`. Python 3.14.10.

### Files

| Files | Count | Compared with | Result |
|---|---:|---|---|
| r .05 texts, lines and layout | 20 | `results/t530/` | byte-identical |
| r 0 texts (`r000_*`) | 20 | 90fda9a | byte-identical |
| T522-arm texts (`t522_arm/`) | 20 | 90fda9a | byte-identical |
| `controls.md`, `t530.json`, `t530.md` | 3 | `results/t530/` | byte-identical |
| `t530.log` | 1 | `results/t530/` | same 115 lines, in another worker order |
| `t530.svg` | 1 | `results/t530/` | all 60 marks equal; only the host line differs |

The host line reads `Apple M5, 32 GB, macOS 27.0.1` in T530 and `Apple M5 Pro, 48 GB, macOS 27.2.1` here.

As in T530, main does not keep the r 0 and T522-arm texts. `replay_sha256.txt` lists the 40 replayed hashes.

### Every number

`numbers.csv` lists all 1,349 values of `t530.json` (986 of them numbers) side by side. None differs.
`replay/t530.md` holds the per-seed and T448 trait tables, byte-identical to T530's.

### F600 against the replay

| Quantity | F600 | Replay A / B | Match |
|---|---|---|---|
| Seeds matching drift | 5/5 in A and B | 5 / 5 | yes |
| Median drift rho | +.202 / +.311 | +.202 / +.311 | yes |
| Voynich drift rho | +.27 / +.26 | +.267 / +.255 | value yes; B rounds to +.25 |
| Median edge excess | .120 / .239 | .120 / .239 | yes |
| Voynich edge excess | .138 / .250 | .138 / .250 | yes |
| r 0 edge excess | .124 / .237 | .124 / .237 | yes |
| Edge excess against r 0 | -3.5% / +0.6% | -3.5% / +0.6% | yes |
| T522 strict against r 0 | lost 15-21% | -15.4% / -20.6% | yes |
| Median split share | 8.1% / 29.9% | 8.1% / 29.9% | yes |
| Median near-repeat | -14.6% / -13.0% | -14.6% / -13.0% | yes |
| T448 traits missed, A | 2-6, median 4 | 2-6, median 4 | yes |
| T448 traits missed, B | 2-3 | 2-3 | yes |
| B misses | word-pair MI, near-repeats, halves MI on 4 seeds | the same | yes |
| Edge trait matched, A | 2/5 | 2/5 | yes |
| Draws with no legal edit | about a fifth | 21.0% / 22.0% | yes |
| Lowest recovery | >= 99.48% on 30 texts | 99.48% on 30 | yes |
| Edge glyphs changed, shared spellings | none | 0, 0 | yes |
| T522 B seed 540 reproduced | byte for byte | lines and layout | yes |
| B seed 590 misses | word-pair MI, near | the same | yes |

F600's "closest any model has come in B" compares across the ledger. T530's scripts do not compute it, so it is not checked here.

### Rounding slip

`findings.csv:601` gives the Voynich B drift rho as +.26.
`results/t530/t530.json:1663` and `replay/t530.json:1663` both hold 0.2545352028392144, which rounds to +.25.
`results/t530/t530.md:29` prints +0.255, so the value was likely rounded twice. The verdict does not use it.
