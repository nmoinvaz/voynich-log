## T1469: independent recount of T419b (#1072)

**Verdict: supported.** All 122 deciding checks pass. Both layouts' controls pass, and the call
follows in A and B, ZL and IT2a: "partly set by the body; declension-like classes". Token, body,
closer and H values match to the last printed digit.

| Checks | Pass | Total |
|---|---:|---:|
| Deciding | 122 | 122 |
| Not deciding | 118 | 120 |

| F458 figure | T419 | Recount |
|---|---|---|
| R, Voynich A | .15 to .16 | .154 to .160 |
| R, Voynich B | .22 | .216 to .218 |
| R, natural | .43 to .50 | .430 to .498 |
| R, Timm / Naibbe | .23 / .27 | .2314 / .2705 |
| Breadth, Voynich | .61 to .73 | .611 to .727 |
| Breadth, natural | .24 to .27 | .239 to .273 |
| Class share, Voynich | .58 to .76 | .580 to .760 |
| Class share, natural | .38 to .47 | .393 to .464 |
| Class share, Timm / Naibbe | .75 / .57 | .748 / .570 |
| Free / class plant, B | .000 / 1.22 | .0003 / 1.221 |
| No-class plant | .36 to .38 | .348 to .398 |

Every row with its tolerance and source line is in `checks.csv`.

### The blind reading missed

The report does not define the closing unit. The plan read it as the last unit plus the a, o, e, i
run before it. On ZL A that gave 166 closers against 41, 57 bodies against 72, and R .092 against
.160. The counts are exact under the code's rule: `[ao]?i*[nrlmsg]` or `y`, else "none", with empty
bodies kept.

The direction of the result does not depend on this. In all four split readings of `blind.tsv`, each
Voynich row has R below and Q3 above every natural row of its layout. V2 changes only the Voynich
rows, so it is compared with the primary natural rows.

### Unstated steps

`unstated.csv` lists each step the report leaves open, both conventions and the effect. All deciding
values are judged under the code's convention. The report states none of these:

* the closing unit, and the split of natural words;
* the classes (3-class KL k-means, 20 restarts);
* breadth (distinct closers expected in 20 tokens of a body);
* the pages of Timm's and Naibbe's text (300 words in 10-word lines);
* the plants and the thresholds of the reading rule.

The script's docstring and code state them.

### How the draw values were judged

`scripts/t1469_reviewed.py` imports no T419 module. It repeats the code's procedure, with the same
draw counts, over 10 seeds (3 for Q2, Q4 and Q5). SE_target is the sd of one run and SE_own is
sd / sqrt(seeds). This replaces the plan's per-statistic SE formulas, which did not cover k-means
restarts or the single breadth shuffle.

### Hash seeds

The two T419b scripts were replayed after the blind counts were pushed. Every cell of
`results/t419b/t419b.md` is identical under seeds 0 to 4, except the no-class plant.
`results/t419b2/t419b2.md` is identical under seed 0.

| Layout | Logged | Seed 0 | Seed 1 | Seed 2 | Seed 3 | Seed 4 |
|---|---:|---:|---:|---:|---:|---:|
| A | .38 | .38 | .39 | .40 | .38 | .40 |
| B | .36 | .34 | .35 | .33 | .34 | .35 |

B's logged .36 is not among the five seeds. It lies inside the 10 independent repeats (.338 to
.371). The control passes under every value, since the lowest natural Q3 is .43 in A and .39 in B.

### Two misses, neither deciding

| Cell | T419 | Recount | Spread of the same procedure |
|---|---:|---:|---|
| `t419b.md:13` Italian B Q5 | .66 | .637 | 30 seeds: .606 to .662, 6 at or above .655 |
| `t419b.md:18` Naibbe previous-glyph z | 10.0 | 7.3 | 100 sets of 40 draws: 5.2 to 10.1, 2 at or above 9.95 |

The replay gives the logged value in both, so both are draw spread (`misses.txt`).

### Text slips

The slip does not change the call. `findings.csv:459` (F458) gives the natural class share as .38 to .47. T419b's table
   (`results/t419b/t419b.md:7-9,12-14`) has .39 to .46. The range .38 to .47 is T419b2's "Q3 (null)"
column (`results/t419b2/t419b2.md:7-9,12-14`). `results/t419/SUMMARY.md:8` has the same slip, and
`tasks.csv:1470` repeats it.

### Independence

The plan (f6a2944f) and the blind counts (93fa645b) were pushed before any T419 script or log was
opened. Besides the report, the T419 task row and F458, this was seen before the counts:

* STRUCTURE.md line 39, which restates F458.
* The task rows of T1469, T431 ("tokens with both parts") and T1468, and findings F457 and F459 to
  F461.
* An earlier runner's handover note saying T419b's no-class plant follows the hash seed, as the
  issue does.
* Another handover note saying the t328 line loader drops words with `?`, `@NNN;` or an apostrophe.
  T419b turned out to import that loader. `plan.md` does not list this note. The plan's own reading
  kept apostrophe words, against it.

Scripts read in earlier tasks: t201_205, t156_161, t162_169, t184_192, t177_183, t193_200,
t062_burst, t252_joins, t342_near_repeats, t057_edge_cells, t045_separators, vx, the T142/T146
scripts, the T125/T126 code and t418b_head_by_section. None is a T419b script. `vx.py` is among
T419b's indirect imports. I have no memory of T419's own code.

### Commands

Run from the repo root on the Mac mini with python3.14, as the coordinator asked (the issue names
another machine and Python 3.10). `DL` is `~/Source/voynich-log/dl` and `RS` is
`~/Source/voynich-research`. `PY` is `nice -n 10 python3.14 -I -B`.

| Command | Exit | Two runs |
|---|---:|---|
| `PY scripts/t1469_recount.py DL RS > results/t1469/blind.tsv` | 0 | identical |
| `PY scripts/t1469_reviewed.py DL RS > results/t1469/reviewed.tsv` | 0 | identical |
| `PY scripts/t1469_checks.py` | 0 | identical |
| `PY scripts/t1469_effects.py DL RS` | 0 | identical |
| `PY scripts/t1469_misses.py DL RS > results/t1469/misses.txt` | 0 | identical |
| `sh scripts/t1469_replay.sh RS DL results/t1469/replay` | 0 | run once |

The replay runs without `-I`, so that `PYTHONHASHSEED` applies.
