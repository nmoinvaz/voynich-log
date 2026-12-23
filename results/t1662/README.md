# T1662: recount of T1640

**Verdict: supported, thin.** All 46 deciding values hold under T1640's conventions, and so do the gates and
the call. Its code, rerun unchanged, gives the logged files back.

**The blind run read mixed.** Its counts, D values and gates matched, and every q95 and q99 was within
tolerance. Its own seed-1640 stream put `o` / `qo` under q99 (.0252 against D .0247), so the call differed.
The texts do not say how the null draws its orders, so T1640's method decides.

Rule, tolerances and order of work: [plan.md](plan.md). Rows: [blind.csv](blind.csv), [checks.csv](checks.csv).
Open steps: [unstated.csv](unstated.csv). The reviewed branch is
`origin/runs/i1243-t1640`.

## Deciding values (GC2a, 186 pages, 3,202 lines, 742 opening lines dropped)

| Pair | Value | T1640 | Blind recount | Tolerance | T1640 code rerun |
|---|---|---:|---:|---:|---:|
| ch / sh | D | +.0244 | +.0244 | exact | +.0244 |
| ch / sh | q95 | +.0201 | +.0207 | .0052 | +.0201 |
| ch / sh | q99 | +.0285 | +.0304 | .0091 | +.0285 |
| ch / sh | p | .026 | .037 | .032 | .026 |
| o / qo | D | +.0247 | +.0247 | exact | +.0247 |
| o / qo | q95 | +.0178 | +.0177 | .0036 | +.0178 |
| o / qo | q99 | +.0245 | +.0252 | .0073 | +.0245 |
| o / qo | p | .011 | .012 | .020 | .011 |
| t / k | D | -.0410 | -.0410 | exact | -.0410 |
| t / k | q95 | -.0221 | -.0188 | .0045 | -.0221 |
| t / k | q99 | -.0294 | -.0258 | .0082 | -.0294 |
| t / k | p | .001 | .001 | .007 | .001 |

A and B means, twin pair counts (11, 20, 20) and twins in the direction (7/11, 13/20, 13/20) are exact.

## Controls (GC2a, blind)

| Pair (T1640 / recount) | Planted D | Mean q99 | Planted pass of 20 | Unplanted pass of 20 | Gate |
|---|---:|---:|---:|---:|---|
| ch / sh | .0469 / .0528 | .0287 / .0284 | 19 / 20 | 0 / 0 | passes |
| o / qo | .0468 / .0516 | .0242 / .0241 | 20 / 20 | 0 / 0 | passes |
| t / k | .0482 / .0511 | .0272 / .0279 | 20 / 19 | 0 / 1 | passes |

## `o` / `qo` against other null seeds

The frozen seed passes by .0002. D is +.02473.

| Null | Seeds | Passing q99, `<%>` or `@` | Passing q99, `<%>` only | Frozen seed 1640 |
|---|---|---:|---:|---|
| T1640's code, integer seeds | 0 to 99 | 65/100 | 66/100 | passes; `<%>` only fails |
| T1640's post hoc, its own seed strings | 100 | 63/100 | 61/100 | |
| Recount's shuffle, integer seeds | 0 to 99 | 70/100 | 63/100 | fails; `<%>` only passes |

- Under T1640's code, q99 runs from .0215 to .0273 over seeds 0 to 99.
- p over 100,000 orders is .0094 under T1640's code and .0091 under the recount's.
- About one seed in three would read mixed. All 100 seeds keep `o` / `qo` above q95.

## Blind misses

Six of 141 rows. All come from the random stream (U05). None is a loader or arithmetic difference.

| Row | Deciding | T1640 | Blind |
|---|---|---|---|
| `o` / `qo` result | yes | passes | beyond q95 only |
| Call | yes | supported | mixed |
| `<%>` only: pairs beyond q99 | no | 1 | 2 |
| `<%>` only: would read | no | mixed | supported |
| `!` words kept: pairs beyond q99 | no | 2 | 1 |
| `!` words kept: would read | no | supported | mixed |

The recount's loader gives the same pages, lines and words as T1640's on GC2a and IT2a, first lines dropped
and kept. T1640's null on those lines gives +.02451 at seed 1640, which passes. No brace group is in GC2a or
IT2a, so the loader that T796 changed plays no part.

## Rerun of T1640's code

`pairs`, `control`, `score` and `posthoc` ran on a copy of the branch. The five scripts match the branch by
git hash. All four `.md` files are byte-identical under Python 3.14. The four `.json` files differ only in
the last bit of some floats (largest gap under 1e-16). With `sum()` adding left to right, as before Python
3.12, all eight files are byte-identical.

## Exposure

- The values to reproduce were known: both reports print them. The recount was blind to code only.
- Before the blind push: the T1640 and T1615 `README.md` and `plan.md`, both task rows, the issue, the input
  files' line format and characters, and the T442b `GC` table.
- No T1640, T1615, T1607 or T442 script was opened before commit `920805a7` was pushed.

## Text slips

None that changes a value. T1640's `plan.md` says the code calls `scripts/t1615.py` and hashes
`t442_ivtff.py`; it does not name `t442_load.py`, which also loads GC2a. Neither plan says that the null
orders lines by sorting on random keys.

## Commands

Python 3.14 standard library, one process at `nice -n 10`, from the repository root. `<dl>` is the download
folder, `<copy>` a `git archive` of the T1640 branch (`scripts`, `results/t1640`, `results/t442`) and
`<scratch>` a temporary folder.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1662.py <dl> results/t1662/mine.json` | 0 |
| `python3.14 -I -B scripts/t1662_compare.py results/t1662/mine.json results/t1662/blind.csv` | 0 |
| `bash scripts/t1662_rerun.sh <copy> <dl> <scratch>` (first try, ended by a signal during `control`; cause unknown) | 144 |
| `bash scripts/t1662_rerun.sh <copy> <dl> <scratch>` (every step in it exits 0) | 0 |
| `bash scripts/t1662_plainsum.sh <copy> <dl> <scratch>` (every step and `cmp` exits 0) | 0 |
| `python3.14 -I -B scripts/t1662_checks.py <scratch> results/t1662/checks.csv` | 0 |

Inside `t1662_rerun.sh`, `cmp` exits 1 on the four `.json` files and 0 on the four `.md` files. The recount
repeats under `PYTHONHASHSEED=4`: `mine.json` and `blind.csv` are byte-identical (`cmp` exit 0). The first
recount ran with `-I`, so under a random hash seed and not seed 0 as the plan says.
