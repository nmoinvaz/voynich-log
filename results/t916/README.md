# T916: do lines carry a quota of word classes? (#519)

**Verdict: CONTROL-FAILED.** The Bible controls call "quota" in 13 to 31 of 190 natural stretches per class (bar 9), so natural text is not exchangeable under this null. The B reading below is descriptive and outside the verdict: no class calls quota in either B reading, and Q, Y and L run clustered.

![R per class](t916.svg)

## What ran
| Step | Result |
|---|---|
| Plan (`plan.md`, sha256 in `plan.sha256`) | frozen before any manuscript R |
| Plant pilot, 200 copies, plants only | B cells passed every bar at R .80, .93, 1.25 |
| Gates, 1,000 copies, 4 cells x 6 classes | all 72 B rows pass; 26 of 72 A rows info-FAIL (A power, outside the verdict) |
| Controls, 190 Bible stretches | natural "quota" 13, 24, 26, 31, 19, 18 for G, Q, C, Y, N, L (bar 9): FAIL; re-dealt copies 4, 3, 4, 1, 3, 0 of 1,900 (bar 30): pass |
| `python -I` rerun, 8 files | 8 of 8 byte-identical |
| Score and beside | run after the commit of gates and controls (see Deviations) |

## Gates (B, 1,000 copies each)
| Gate | Bar | IT2a-B range over 6 classes | ZL3b-B range |
|---|---|---|---|
| quota plant (R .80) called quota | >= 900 | 998 to 1,000 | 997 to 999 |
| re-dealt copy called quota | <= 30 | 0 | 0 |
| re-dealt copy called even | >= 800 | 976 to 984 | 970 to 993 |
| weak plant (R .93) called quota | <= 200 | 26 to 52 | 35 to 130 |
| cluster plant (R 1.25) called clustered | >= 900 | 999 to 1,000 | 997 to 1,000 |
| block plant called quota | <= 30 | 0 | 0 |

## Manuscript R (descriptive, B)
Natural Bible stretches (B-size, 95) run R .79 to 1.5 around a median near 1, so the null is too narrow for natural text in both tails. Timm and Naibbe texts (21) run pooled R .94 to 1.16.

| Class | IT2a-B R (95%) | ZL3b-B R (95%) | Call, both readings | Bible 5 / 50 / 95% |
|---|---|---|---|---|
| G | 1.074 (.998 to 1.155) | 1.102 (1.007 to 1.204) | even | .832 / .983 / 1.136 |
| Q | 1.157 (1.095 to 1.218) | 1.161 (1.097 to 1.222) | clustered | .793 / 1.038 / 1.292 |
| C | .912 (.862 to .964) | .905 (.859 to .956) | undecided (p .0017, .0005) | .820 / 1.024 / 1.192 |
| Y | 1.179 (1.101 to 1.264) | 1.183 (1.109 to 1.262) | clustered | .824 / 1.008 / 1.463 |
| N | 1.070 (.991 to 1.151) | 1.085 (1.008 to 1.160) | even | .842 / 1.031 / 1.436 |
| L | 1.082 (1.015 to 1.153) | 1.113 (1.047 to 1.182) | even | .865 / .979 / 1.143 |
| pooled | 1.083 | 1.094 | | |

Under the filed rule the B reading would have been REFUTED (G, Q, Y, N, L even or clustered in both readings), but the failed control means it does not count.
C is the only class below 1 (R .91). It misses the .88 bar and sits inside the Bible range.
A: Y and L are clustered in both readings (R 1.17 to 1.24); no A class calls quota.

## Beside (no verdict)
* Paragraph-first lines removed: the B calls do not change (Q, Y clustered; C .90 to .90 undecided).
* Timm and Naibbe: no text calls quota in any class (0 of 21 each). Their R medians sit at 1.07 to 1.17, near the manuscript's B values.
* Dante verse (lines 400 to 19,000, letter-set classes): C and N clustered (1.17, 1.16), others even.
* Hands 1, 2, 3: not run. The parse has no hand or quire labels.

## Deviations
1. **Control failed.** The filed bar (natural calls quota <= 5%, 9 of 190 per class) failed in all six classes. The verdict is control-failed per the plan. Natural text varies more than the exchange null on a 400-word page (topic drift, repeated function words), in both tails.
2. **Descriptive scoring after the failure.** `cmd_score` first refused to run when a control failed. After the controls failed I changed it to compute the manuscript R and label the verdict control-failed, following the coordinator's T912 ruling. Gates and controls were committed and pushed (cb9fa10f) before that edit and before any manuscript R.
3. **Plant sizes and bars from a plant pilot.** Targets R .80, .93 and 1.25 and the 800 "even" bar were set from a 200-copy run on plants only. No manuscript R was used. No bar changed after the plan froze.
4. **Gate 5 as built.** The filed gate was a smooth line-to-line drift plant with a bar of "quota not called in >= 970 of 1,000". I built a block plant (a run of a third of the page's consecutive lines holds the class, R about 1.25) with the bar "called quota in <= 30". It tests the same thing: slow page variation does not fake a quota. The plan states it.
5. **G definition.** The filed margin share (.06) counted only k, t, p, f first glyphs. The plan adds words starting cth, ckh, cph, cfh, which raises G to .06 to .07 in B and .12 in A. The Bible mapping uses .12 for A.
6. **Bible and Dante mapping.** Both A-size and B-size stretches wrap to ZL3b line lengths. Classes are the first-letter or last-letter set whose share is nearest the manuscript share. Dante uses the B shares.
7. **A gates.** 26 of 72 A rows info-FAIL, mostly the "even" reachability (A has about 880 lines). Per the plan they do not enter the verdict.
8. **Hands** are not run.

## Files
`plan.md`, `plan.sha256`, `gates_*.csv`, `gates.csv`, `controls_part*.csv`, `controls_stretches.csv`, `controls.csv`, `determinism.csv`, `scores.csv`, `beside.csv`, `verdict.txt`, `t916.svg`; scripts `t916_quota.py`, `t916_graph.py`.
