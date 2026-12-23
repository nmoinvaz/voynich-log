# T1137 plan: replay T450 (written before any replay run)

Rule (issue #740, fixed): rerun T450's committed script unchanged and compare every number in results/t450/ and F546.
Supported if every decisive number reproduces exactly. Refuted if a decisive number differs. Undecided if a script cannot run.

## Setup
- Worktree of origin/main at 1483b259, branch runs/i740-t1137.
- `scripts/t450_lull.py` and everything it imports are unchanged since ad5b7131, the commit that added T450's results. So is results/t448/t448.json.
- No path fix, patched copy or worker limit is needed. No solver is called, so none is built (last solver commit: 73d38a1c).
- python3.14 -I -B (3.14.10, arm64 macOS). T450 ran on an x86 Linux sprite.
- Inputs: REPO=~/Source/voynich-research (816e49d), DL=~/Source/voynich-log/dl.

| Input | sha256 |
|---|---|
| voynich_20261028/data/ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| voynich_phase6/data/timm_generated_text.txt | 75e3bab72b7b9104d43efa048a17d53986df8f54088f9b4a2a9c9fb578c1bce2 |
| dl/bible/Latin.xml | 5bba9f75c06858a28ebe7b2fcc19cc32b3fbf587d6bc237ceac6fe7addd3df31 |
| dl/pliny/phi0978.phi001.perseus-lat2.xml | 113b3df1fa7efe9fbb337fac01aec07cee474ca533386c1b6f3332fd34251c37 |

## Commands (`scripts/t1137_run.sh`)
```
S=scripts/t450_lull.py
A="$REPO $DL/bible $WORK $DL results/t1137/replay"
nice -n 10 python3.14 -I -B -u $S $A controls
nice -n 10 python3.14 -I -B -u $S $A A   2> results/t1137/replay/run_A.log    # A and B in parallel
nice -n 10 python3.14 -I -B -u $S $A B   2> results/t1137/replay/run_B.log
nice -n 10 python3.14 -I -B -u $S $A report
```
The scripts take their own seed (450); no other argument is chosen here.

## Run time
The `controls` step took 0.21 s wall into a throwaway folder. T450's time files give 25 s (A) and 37 s (B).
Expected total is about 1 min of one process, so the full replay runs with no subset.

## What is compared (`scripts/t1137_compare.py`)
- control1.md, run_A.log, run_B.log: byte for byte.
- t450.md, res_A.json, res_B.json: byte for byte, then every value.
- Every number quoted in REPORT.md and F546, recomputed from the replay.

Decisive: control outcomes, both verdict lines, every trait cell and match mark at printed precision, miss counts.

Not decisive, declared now:
- Full-precision `drift` rho in res_*.json and in t450.md's control-2 lines. `js()` (scripts/t156_161.py:102) sums over a
  set, so rho moves with Python's hash seed, which `-I` leaves random. F546 records this.
  Expected: |difference| < 1e-3 and the same p.
- Float differences below printed precision from x86 vs arm64 libm.
- time_A.txt, time_B.txt (timings). sources.md's page hashes: the script does not read those pages and they are not on this machine.

Side check, not decisive: `scripts/t1137_hashseed.py` recomputes drift under PYTHONHASHSEED 1, 2, 3, to test
REPORT.md's claim that rho moves about 1e-5 with the seed.
