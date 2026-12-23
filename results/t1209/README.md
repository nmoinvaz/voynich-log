# T1209 (#812): does T659 reproduce on a replay of its own scripts?

**supported.** The replayed `tables.md` is byte-identical to `results/t659/tables.md`.
78 of 78 values logged in T659's README and F738 match, and 115 of 115 table cells.
T659's verdict stays undecided.

The full run took 7 s, with no subset. See [plan](plan.md).

## Commands and exit codes

`scripts/t1209_run.sh results/t1209/replay` exited 0. Its steps:

| Step | Exit | Expected | Stopped at |
|---|---:|---:|---|
| replay | 0 | 0 |  |
| `--mutate=left` | 1 | 1 | ValueError: right alignment failed |
| `--mutate=join` | 1 | 1 | ValueError: suffix fixture failed |
| `--mutate=self` | 1 | 1 | ValueError: ZL self-agreement failed |
| `--mutate=plant` | 1 | 1 | replacement controls failed |
| `--mutate=center` | 1 | 1 | ValueError: centered excess fixture failed |
| `cmp` of `tables.md` | 0 | 0 | |

Two more commands followed, and both exited 0:

```sh
nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B scripts/t1209_bounds.py > results/t1209/replay/unrounded.txt
python3.14 -I -B scripts/t1209_compare.py   # writes this file
```

`t1209_bounds.py` was added after the first comparison. The table prints the pooled upper bound as +10.555,
and F738 gives +10.56. The unrounded bound is 10.55523, so F738 rounds it correctly.
Gaps and bounds are therefore compared from [the unrounded values](replay/unrounded.txt).

The one change from T659's command is the interpreter: `uv` Python 3.14.10 with NumPy 2.5.5, not its venv.
No old script was changed. New: `scripts/t1209_run.sh`, `t1209_bounds.py` and `t1209_compare.py`.

## Logged values

In this table, `README.md` is [T659's](../t659/README.md) and F738 is in `findings.csv`.

| Value | Where logged | Logged | Replayed | Same |
|---|---|---|---|---|
| A paired lines | README.md:10 | 1,395 | 1,395 | yes |
| A last-word agreement | README.md:10 | 97.348% | 97.348% | yes |
| A first-word agreement | README.md:10 | 89.319% | 89.319% | yes |
| A gap | README.md:10 | +8.029 | +8.029 | yes |
| A interval low | README.md:10 | +6.250 | +6.250 | yes |
| A interval high | README.md:10 | +9.917 | +9.917 | yes |
| A unanimous m | README.md:33 | 161 | 161 | yes |
| A unanimous endings | README.md:33 | 1,413 | 1,413 | yes |
| A m share | README.md:33 | 11.394% | 11.394% | yes |
| A unanimous m again | README.md:33 | 161 | 161 | yes |
| A any m | README.md:33 | 170 | 170 | yes |
| B paired lines | README.md:11 | 2,292 | 2,292 | yes |
| B last-word agreement | README.md:11 | 98.429% | 98.429% | yes |
| B first-word agreement | README.md:11 | 88.525% | 88.525% | yes |
| B gap | README.md:11 | +9.904 | +9.904 | yes |
| B interval low | README.md:11 | +8.016 | +8.016 | yes |
| B interval high | README.md:11 | +11.837 | +11.837 | yes |
| B unanimous m | README.md:34 | 414 | 414 | yes |
| B unanimous endings | README.md:34 | 2,306 | 2,306 | yes |
| B m share | README.md:34 | 17.953% | 17.953% | yes |
| B unanimous m again | README.md:34 | 414 | 414 | yes |
| B any m | README.md:34 | 424 | 424 | yes |
| Pooled paired lines | README.md:12 | 3,687 | 3,687 | yes |
| Pooled last-word agreement | README.md:12 | 98.020% | 98.020% | yes |
| Pooled first-word agreement | README.md:12 | 88.826% | 88.826% | yes |
| Pooled gap | README.md:12 | +9.194 | +9.194 | yes |
| Pooled interval low | README.md:12 | +7.860 | +7.860 | yes |
| Pooled interval high | README.md:12 | +10.555 | +10.555 | yes |
| Pooled unanimous m | README.md:35 | 575 | 575 | yes |
| Pooled unanimous endings | README.md:35 | 3,719 | 3,719 | yes |
| Pooled m share | README.md:35 | 15.461% | 15.461% | yes |
| Pooled unanimous m again | README.md:35 | 575 | 575 | yes |
| Pooled any m | README.md:35 | 594 | 594 | yes |
| ZL3b F391 excess | README.md:39 | +0.142 | +0.142 | yes |
| ZL3b unanimous excess | README.md:39 | +0.14219 | +0.14219 | yes |
| ZL3b change | README.md:39 | +0.14% | +0.14% | yes |
| ZL3b shuffle z | README.md:39 | 32.22 | 32.22 | yes |
| IT2a F391 excess | README.md:40 | +0.152 | +0.152 | yes |
| IT2a unanimous excess | README.md:40 | +0.14418 | +0.14418 | yes |
| IT2a change | README.md:40 | −5.14% | −5.14% | yes |
| IT2a shuffle z | README.md:40 | 31.76 | 31.76 | yes |
| lines with one word in a reading | README.md:19 | Twenty | Twenty | yes |
| unanimous line ends | README.md:27 | 3,719 | 3,719 | yes |
| readable line ends | README.md:27 | 3,793 | 3,793 | yes |
| line ends all read m | README.md:28 | 575 | 575 | yes |
| line ends any reads m | README.md:28 | 594 | 594 | yes |
| lines with different last words | README.md:53 | 753 | 753 | yes |
| joinable lines | README.md:53 | 727 | 727 | yes |
| lines resolved by joining two | README.md:54 | none | none | yes |
| common suffix lines | README.md:56 | 352 | 352 | yes |
| of discrepant lines | README.md:56 | 753 | 753 | yes |
| common suffix share | README.md:56 | 46.746% | 46.746% | yes |
| verdict | README.md:3 | Undecided | Undecided | yes |
| deliberate failures | README.md:77 | All five | All five | yes |
| self-agreement | README.md:71 | Self-agreement was perfect | Self-agreement was perfect | yes |
| replacement controls | README.md:70 | Both replacement controls passed all twenty trials | Both replacement controls passed all twenty trials | yes |
| verdict | F738 (verdict) | undecided | undecided | yes |
| pooled last-word agreement | F738 (finding) | 98.02% | 98.02% | yes |
| pooled first-word agreement | F738 (finding) | 88.83% | 88.83% | yes |
| pooled gap | F738 (finding) | +9.19 | +9.19 | yes |
| pooled interval low | F738 (finding) | +7.86 | +7.86 | yes |
| pooled interval high | F738 (finding) | +10.56 | +10.56 | yes |
| line ends all read m | F738 (finding) | 575 | 575 | yes |
| line ends any reads m | F738 (finding) | 594 | 594 | yes |
| ZL3b unanimous excess | F738 (finding) | +.142 | +.142 | yes |
| IT2a unanimous excess | F738 (finding) | +.144 | +.144 | yes |
| ZL3b F391 excess | F738 (finding) | +.142 | +.142 | yes |
| IT2a F391 excess | F738 (finding) | +.152 | +.152 | yes |
| A gap | F738 (key_numbers) | +8.03 | +8.03 | yes |
| B gap | F738 (key_numbers) | +9.90 | +9.90 | yes |
| unanimous line ends | F738 (key_numbers) | 3,719 | 3,719 | yes |
| readable line ends | F738 (key_numbers) | 3,793 | 3,793 | yes |
| lines with different last words | F738 (key_numbers) | 753 | 753 | yes |
| common suffix lines | F738 (key_numbers) | 352 | 352 | yes |
| lines resolved by joining two | F738 (key_numbers) | none | none | yes |
| self-agreement | F738 (controls) | self-agreement 100% | self-agreement 100% | yes |
| replacement controls | F738 (controls) | planted line-final changes found and all-position changes not | planted line-final changes found and all-position changes not | yes |
| tables | F738 (controls) | tables identical | tables identical | yes |

Numbers in T659's plan are settings, not results.

## Table cells

### ZL controls in points

| Row | Column | Logged | Replayed | Same |
|---|---|---|---|---|
| None | Trials | 1 | 1 | yes |
| None | Minimum | 0 | 0 | yes |
| None | Maximum | 0 | 0 | yes |
| None | Passes | 3912/3912 and 3912/3912 | 3912/3912 and 3912/3912 | yes |
| Last | Trials | 20 | 20 | yes |
| Last | Minimum | -5.010 | -5.010 | yes |
| Last | Maximum | -4.934 | -4.934 | yes |
| Last | Passes | 20 | 20 | yes |
| All | Trials | 20 | 20 | yes |
| All | Minimum | -0.690 | -0.690 | yes |
| All | Maximum | +0.818 | +0.818 | yes |
| All | Passes | 20 | 20 | yes |

### Paired word-final glyph agreement

| Row | Column | Logged | Replayed | Same |
|---|---|---|---|---|
| A | Pages | 114 | 114 | yes |
| A | Lines | 1395 | 1395 | yes |
| A | Single | 6 | 6 | yes |
| A | Last | 1358 | 1358 | yes |
| A | Last-% | 97.348% | 97.348% | yes |
| A | First | 1246 | 1246 | yes |
| A | First-% | 89.319% | 89.319% | yes |
| A | Gap | +8.029 | +8.029 | yes |
| A | Low | +6.250 | +6.250 | yes |
| A | High | +9.917 | +9.917 | yes |
| A | Verdict | undecided | undecided | yes |
| B | Pages | 82 | 82 | yes |
| B | Lines | 2292 | 2292 | yes |
| B | Single | 14 | 14 | yes |
| B | Last | 2256 | 2256 | yes |
| B | Last-% | 98.429% | 98.429% | yes |
| B | First | 2029 | 2029 | yes |
| B | First-% | 88.525% | 88.525% | yes |
| B | Gap | +9.904 | +9.904 | yes |
| B | Low | +8.016 | +8.016 | yes |
| B | High | +11.837 | +11.837 | yes |
| B | Verdict | undecided | undecided | yes |
| AB | Pages | 196 | 196 | yes |
| AB | Lines | 3687 | 3687 | yes |
| AB | Single | 20 | 20 | yes |
| AB | Last | 3614 | 3614 | yes |
| AB | Last-% | 98.020% | 98.020% | yes |
| AB | First | 3275 | 3275 | yes |
| AB | First-% | 88.826% | 88.826% | yes |
| AB | Gap | +9.194 | +9.194 | yes |
| AB | Low | +7.860 | +7.860 | yes |
| AB | High | +10.555 | +10.555 | yes |
| AB | Verdict | undecided | undecided | yes |

### All readable last words

| Row | Column | Logged | Replayed | Same |
|---|---|---|---|---|
| A | Inventory | 1557 | 1557 | yes |
| A | Readable | 1450 | 1450 | yes |
| A | Unanimous | 1413 | 1413 | yes |
| A | Agreement | 97.448% | 97.448% | yes |
| A | m | 161 | 161 | yes |
| A | Share | 11.394% | 11.394% | yes |
| A | Any-m | 170 | 170 | yes |
| A | m-agreement | 94.706% | 94.706% | yes |
| B | Inventory | 2467 | 2467 | yes |
| B | Readable | 2343 | 2343 | yes |
| B | Unanimous | 2306 | 2306 | yes |
| B | Agreement | 98.421% | 98.421% | yes |
| B | m | 414 | 414 | yes |
| B | Share | 17.953% | 17.953% | yes |
| B | Any-m | 424 | 424 | yes |
| B | m-agreement | 97.642% | 97.642% | yes |
| AB | Inventory | 4024 | 4024 | yes |
| AB | Readable | 3793 | 3793 | yes |
| AB | Unanimous | 3719 | 3719 | yes |
| AB | Agreement | 98.049% | 98.049% | yes |
| AB | m | 575 | 575 | yes |
| AB | Share | 15.461% | 15.461% | yes |
| AB | Any-m | 594 | 594 | yes |
| AB | m-agreement | 96.801% | 96.801% | yes |

### Final-word disagreement

| Row | Column | Logged | Replayed | Same |
|---|---|---|---|---|
| A | Discrepant | 285 | 285 | yes |
| A | Joinable | 271 | 271 | yes |
| A | Joined | 0 | 0 | yes |
| A | Joined/all | 0.000% | 0.000% | yes |
| A | Flexible | 139 | 139 | yes |
| A | Flexible/all | 48.772% | 48.772% | yes |
| B | Discrepant | 468 | 468 | yes |
| B | Joinable | 456 | 456 | yes |
| B | Joined | 0 | 0 | yes |
| B | Joined/all | 0.000% | 0.000% | yes |
| B | Flexible | 213 | 213 | yes |
| B | Flexible/all | 45.513% | 45.513% | yes |
| AB | Discrepant | 753 | 753 | yes |
| AB | Joinable | 727 | 727 | yes |
| AB | Joined | 0 | 0 | yes |
| AB | Joined/all | 0.000% | 0.000% | yes |
| AB | Flexible | 352 | 352 | yes |
| AB | Flexible/all | 46.746% | 46.746% | yes |

### T375 centered line-final m

| Row | Column | Logged | Replayed | Same |
|---|---|---|---|---|
| Original ZL3b | Lines | 4023 | 4023 | yes |
| Original ZL3b | Scored | 2581 | 2581 | yes |
| Original ZL3b | Excess | +0.14206 | +0.14206 | yes |
| Original ZL3b | z | 36.17 | 36.17 | yes |
| Original ZL3b | F391 | +0.142 | +0.142 | yes |
| Original ZL3b | Change | +0.04% | +0.04% | yes |
| Original ZL3b | Within-20% | yes | yes | yes |
| Original IT2a | Lines | 4023 | 4023 | yes |
| Original IT2a | Scored | 2588 | 2588 | yes |
| Original IT2a | Excess | +0.15216 | +0.15216 | yes |
| Original IT2a | z | 33.86 | 33.86 | yes |
| Original IT2a | F391 | +0.152 | +0.152 | yes |
| Original IT2a | Change | +0.10% | +0.10% | yes |
| Original IT2a | Within-20% | yes | yes | yes |
| Unanimous ZL3b | Lines | 3719 | 3719 | yes |
| Unanimous ZL3b | Scored | 2397 | 2397 | yes |
| Unanimous ZL3b | Excess | +0.14219 | +0.14219 | yes |
| Unanimous ZL3b | z | 32.22 | 32.22 | yes |
| Unanimous ZL3b | F391 | +0.142 | +0.142 | yes |
| Unanimous ZL3b | Change | +0.14% | +0.14% | yes |
| Unanimous ZL3b | Within-20% | yes | yes | yes |
| Unanimous IT2a | Lines | 3719 | 3719 | yes |
| Unanimous IT2a | Scored | 2415 | 2415 | yes |
| Unanimous IT2a | Excess | +0.14418 | +0.14418 | yes |
| Unanimous IT2a | z | 31.76 | 31.76 | yes |
| Unanimous IT2a | F391 | +0.152 | +0.152 | yes |
| Unanimous IT2a | Change | -5.14% | -5.14% | yes |
| Unanimous IT2a | Within-20% | yes | yes | yes |
