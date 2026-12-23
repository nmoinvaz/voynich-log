## T1474: recount of T412b (e and i run lengths)

**Verdict: supported**, judged under T412b's code conventions. All 148 deciding values match.

**Caveat: the two A-page calls rest on one random draw.** "Counted" means R at or below the
R of Latin with half its r runs redrawn. T412b made that redraw once (.124; .125 recounted at its seed). Over 100
redraws the bar averages .132 with SD .016.

| Verdict | R in ZL / IT2a | partly free | undecided | counted |
|---|---|---:|---:|---:|
| e A | .139 / .131 | 44% | 19% | 37% |
| e B | .171 / .174 | 100% | 0% | 0% |
| i A | .139 / .145 | 63% | 9% | 28% |
| i B | .087 / .090 | 0% | 1% | 99% |

The columns give the share of redraws that lead to each call (`calls.csv`). F444's B calls
hold. Its "e runs are partly free in A" and "i runs partly free in A" do not survive a
change of redraw seed.

With the bar my plan fixed (the mean of 100 redraws), e A comes out undecided. That would
refute F444's e A call. The plan also said to judge under the code's convention, and the
report does not state the bar's recipe, so the verdict follows the single draw. Both
readings are in `checks.csv`.

### What matched
| Group | Deciding | Result |
|---|---|---|
| Run counts, length shares, letters tested | yes | exact |
| R and interval ends, controls, Voynich, Timm, Naibbe | yes | within tolerance |
| Transcriber agreement: 7410 / .003 and 3866 / .018 | yes | exact |
| Control gate, readings, verdict line | yes | follow |
| F444 key numbers | yes | within tolerance |
| Exploratory table, T412b2 common frames | no | all within tolerance |
| F444 caveat 52 / 19 / 71 | no | exact |
| Calls at the mean bar | no | 2 fail (IT A e, verdict e A) |

### Order of work
1. `plan.md` committed before any count.
2. First-pass counts under the plan (`first/`, `scripts/t1474_count.py`) committed and pushed.
3. T412b's two scripts and the helpers they import were read.
4. Second pass under their conventions (`run1/`, `scripts/t1474_code.py`).

The first pass missed on run counts, mostly because it counted every run. T412b counts only
words with exactly one run. `unstated.csv` lists each such step and its effect, from `effects.csv`. The loader
T412b imports has not changed since it was logged, so no old-loader reading was needed.

### Commands
All from the worktree root, `python3.14`, one process at `nice -n 10`, standard library only.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1474_count.py PART results/t1474/first` | 0 |
| `python3.14 -I -B scripts/t1474_code.py PART results/t1474/run1` (twice) | 0 |
| `PYTHONHASHSEED=0` and `4`, `python3.14 -s -P -B scripts/t1474_code.py PART <scratch>` | 0 |
| `python3.14 -I -B scripts/t1474_checks.py results/t1474/run1 results/t1474/checks.csv results/t1474/calls.csv` (twice) | 0 |
| `python3.14 -I -B scripts/t1474_effects.py results/t1474/effects.csv` (twice) | 0 |

`PART` is each of agree, redraw, voynich, other, controls, common, explore. The repeat
runs and both hash-seed runs are byte-identical (`cmp`). The first pass ran once.

### Text slips in T412's files
1. `findings.csv:445` says i runs in B are "counted (as free as a tally)". The rule's
   "counted" means at or below the half-redrawn bar (.124). The tally-like control, all
   runs redrawn, gives -.004. B's i runs give .087 to .090.
2. `STRUCTURE.md:368` says "e and i stroke counts are free like a tally". R is .09 to .17,
   not the tally's -.004. T412b's own calls are mostly "partly free".
3. `results/t412b/t412b.md:7` and `:26` head a column "Runs". It counts words with exactly
   one run of the letter. The report never says so.
4. `results/t412b/t412b.md` states the control gate but not the reading rule
   (spelled / counted / partly free). Only the script docstring has it.

### Independence
No T412b script or log was opened before the first-pass counts were pushed. A search of
`tasks.csv` and `findings.csv` did show rows T438, T854, T860, T1475 and F443, F445-F447.
T860's row states two things about T412b's agreement count: one run per word with the same
frame, and lengths capped at four. I also read `results/t054.md` and `results/t068.md` to
locate the generator texts.

Code read in earlier tasks: t709_spaces, t709_boot, t646_explore, t646_run, t637_openings,
t653_agreement, t659_final, t442_load, t442_ivtff, t368_agreement, t362_square,
t347_design_sweep, t325_oddity_screen, t130_133, anomaly_map, mx, vx,
scorecard/song_check, T413a and T413c code, and handover notes for T1341-T1436. None is
T412b's script. T412b imports `mx` and `vx`, so I had seen part of its loader chain.

### Departures from the issue text
The issue names surface-laptop-4 and Python 3.10. The coordinator assigned this Mac and
`python3.14`. Timm and Naibbe texts come from `~/Source/voynich-research`, not `dl/`.
No decoding was attempted.
