## T1814: the Gibbs decipherer reads all three harder ciphers blind

Build task: no verdict (issue #1422, [plan.md](plan.md)). The positive control passes. No manuscript text and no benchmark target was solved.

Blind, highest joint of 48 restarts, the decipherer reads plain Naibbe at .9932, the k/t merge at .8949 and four shared units at .9444. It loses letters mostly on the merged or shared units.

![letters recovered per restart](t1814.svg)

### Result per cipher

Letters recovered is T587's count. The ceiling is what a one-letter key reaches with the true splits. Chance is .1164.

| Cipher | Splits | Letters | Ceiling | Merged or shared | Its ceiling | Split match | Restarts >= .5 |
|---|---|---:|---:|---:|---:|---:|---:|
| (a) plain | blind | .9932 | 1.0000 | - | - | .9985 | 24 of 48 |
| (a) plain | true | .9933 | 1.0000 | - | - | 1.0000 | 7 of 12 |
| (b) k/t merged | blind | .8949 | .9430 | .7645 | .8279 | .9707 | 26 of 48 |
| (b) k/t merged | true | .9156 | .9430 | .7847 | .8279 | 1.0000 | 10 of 12 |
| (c) four shared | blind | .9444 | .9585 | .4711 | .5328 | .9965 | 31 of 48 |
| (c) four shared | true | .9450 | .9585 | .4747 | .5328 | 1.0000 | 10 of 12 |

- **The highest joint picks a reading.** In every cell, each restart under .5 ends at least 16,700 nats below the top joint.
- **Reading restarts differ only on (b) blind.** They span .8321 to .8950 there, up to 2,735 nats below the top. Elsewhere they are within 89 nats of it.
- **Earlier annealer runs** read .148 on the k/t merge (F1882) and .146 on shared units (T473's smoke run). Those are other runs and settings, not a paired test.

### The ciphers

All three are the first 23,000 Naibbe words, 34,720 letters.

| Cipher | Units | Merged or shared units | Letter tokens on them |
|---|---:|---:|---:|
| (a) plain | 397 | 0 | 0 |
| (b) k/t merged | 346 | 62 | 11,498 |
| (c) four shared | 393 | 4 | 3,082 |

(b) merges more than k and t. It is T469's build, which also turns first-line p and f into k and line-final m into r:

| Glyph change | Count |
|---|---:|
| t to k | 3,095 |
| cth to ckh | 455 |
| p to k | 240 |
| m to r | 82 |
| f to k | 39 |
| cph to ckh | 11 |

(c) uses T473's `shared_pairs`:

| Kept unit | Rewritten unit | Letters |
|---|---|---|
| P `k` | P `ch` | i, e |
| U `ol` | U `qokain` | a, u |
| U `qokeey` | U `qokaiin` | s, t |
| U `qokeedy` | U `daiin` | r, n |

### Positive control

T580 tune cipher, committed before any cipher was solved ([control.json](control.json)).

| Check | Value | Bar | Result |
|---|---:|---:|---|
| True splits, highest joint of T1801's 12 check 3 restarts | .9971 | >= .90 | pass |
| Stored blind state rescored, relative joint difference | 0 | <= 1e-6 | pass |

x86 Linux reproduces T1801's arm64 macOS results: all 12 joints are equal, and the blind seed 5 restart 0 report (.9078) is byte-identical.

### Reference from the truth

T1801's `reference` state, then argmax sweeps. No bar. In no cell does the climbed reference beat the result, so no search miss shows.

| Cipher | Splits | Result joint | Climbed reference joint | Difference | Reference letters |
|---|---|---:|---:|---:|---:|
| (a) | blind | -160,710.2 | -160,804.3 | +94.1 | .9938 |
| (a) | true | -144,993.2 | -144,993.2 | +0.0 | .9933 |
| (b) | blind | -161,979.8 | -162,326.4 | +346.6 | .8940 |
| (b) | true | -147,214.1 | -147,223.4 | +9.2 | .9148 |
| (c) | blind | -161,886.0 | -161,936.6 | +50.5 | .9434 |
| (c) | true | -146,186.8 | -146,255.0 | +68.2 | .9480 |

### Cost and determinism

| Splits | CPU seconds per restart | Restarts per cipher |
|---|---:|---:|
| blind | 191 to 377 | 48 |
| true | 91 to 110 | 12 |

- Solves ran on four 8-core AMD EPYC sprites, up to 7 at a time each.
- All 192 solve jobs ran twice, the second time on another sprite. All 192 reports are byte-identical. None failed or is missing.
- The problem files hash the same under `PYTHONHASHSEED` 0 to 4 ([problems.sha256](problems.sha256)).
- Scoring ran twice, control and main, with byte-identical outputs. So did the graph.
- The raw reports are not committed. The six result states are in [states/](states/), and every restart's scores are in [restarts.jsonl](restarts.jsonl).

### Commands

All from the worktree root, at `nice -n 10`, with `python3.14 -B -s`. `<scratch>` holds training text and raw reports and stays outside the repo. `SPRITE_RSH` names the remote shell rsync uses to reach a sprite.

```sh
R=~/Source/voynich-research B=~/Source/voynich-log/dl/bible D=~/Source/voynich-log/dl S=<scratch>
```

| Step | Command | Exit |
|---|---|---:|
| Control problems | `scripts/t1814_prep.py $R $B $D $S control` | 0 |
| Build on sprites | `scripts/t1814_run.py $S setup` | 0 |
| Control solves | `scripts/t1814_run.py $S run control 0`, then `pull control 0` | 0 |
| Score control | `scripts/t1814_score.py $R $B $D $S results/t1814 control` | 0 |
| Hash check, K 0 to 4 | `env PYTHONHASHSEED=K ... scripts/t1814_prep.py $R $B $D $S hash` | 0 |
| Cipher problems | `scripts/t1814_prep.py $R $B $D $S main` | 0 |
| First pass | `scripts/t1814_run.py $S run main 0`, then `pull main 0` | 0 |
| Second pass | `scripts/t1814_run.py $S run main 1`, then `pull main 1` | 0 |
| Score | `scripts/t1814_score.py $R $B $D $S results/t1814 main` | 0 |
| Graph | `scripts/t1814_graph.py` | 0 |

### Departures

- **No verdict.** The task brief's general step asks for one. The issue and plan say build only.
- **(b)'s name.** The issue and plan call it "k and t merged". The build they name also merges p, f and line-final m, as listed above. The (b) numbers are for that build.
- **Sparse checkout.** The disk was full when the worktree was made.

### Recommended tasks

- **Let a unit write two letters.** Why: the one-letter key caps shared tokens at .533 and merged tokens at .828. Acceptance: on (c) with true splits shared tokens recover at least .80 and (a) stays at least .99, or it fails. Depends on T1814.
- **Find how much sharing blind reading bears.** Why: (c) shares only 4 of 397 units. Acceptance: (c) with 8, 16 and 32 pairs, each reading at least .90 of its ceiling blind or reported as the limit, with a true-splits control first. Depends on T1814.

### Per restart

Letters recovered and, for b and c, merged or shared letters after the slash.

blind splits:

| restart | a plain | b k/t merged | c four shared |
|---|---|---|---|
| 0 | .0575 | .8593 / .7085 | .9461 / .4977 |
| 1 | .0127 | .8806 / .7314 | .9445 / .4711 |
| 2 | .0386 | .1002 / .0520 | .9462 / .4977 |
| 3 | .9930 | .0258 / .0216 | .9443 / .4711 |
| 4 | .0773 | .8664 / .7270 | .9442 / .4711 |
| 5 | .9931 | .0937 / .0257 | .9420 / .4711 |
| 6 | .1322 | .8826 / .7353 | .9442 / .4711 |
| 7 | .9929 | .1022 / .0791 | .9443 / .4711 |
| 8 | .9929 | .1014 / .0329 | .9444 / .4711 |
| 9 | .0996 | .0850 / .0643 | .9443 / .4711 |
| 10 | .0570 | .8521 / .6887 | .9463 / .4977 |
| 11 | .9926 | .8622 / .7131 | .9462 / .4977 |
| 12 | .0438 | .8950 / .7644 | .0435 / .0256 |
| 13 | .0957 | .0380 / .0359 | .0434 / .0234 |
| 14 | .0574 | .0272 / .0431 | .9443 / .4711 |
| 15 | .0388 | .8867 / .7460 | .9462 / .4977 |
| 16 | .9929 | .0948 / .0773 | .9462 / .4977 |
| 17 | .0195 | .8947 / .7689 | .0302 / .1421 |
| 18 | .9932 | .8646 / .7164 | .9450 / .4977 |
| 19 | .1093 | .8870 / .7400 | .9442 / .4711 |
| 20 | .9925 | .0728 / .0748 | .9443 / .4711 |
| 21 | .0844 | .0276 / .0339 | .9462 / .4977 |
| 22 | .9930 | .8490 / .6990 | .9443 / .4711 |
| 23 | .0082 | .0318 / .0217 | .0106 / .0000 |
| 24 | .9932 | .0543 / .0142 | .0755 / .0746 |
| 25 | .0798 | .8369 / .7106 | .9442 / .4711 |
| 26 | .0385 | .8851 / .7433 | .9443 / .4711 |
| 27 | .0452 | .0393 / .0130 | .0763 / .0532 |
| 28 | .9930 | .8615 / .7140 | .0699 / .1074 |
| 29 | .9934 | .8910 / .7579 | .1048 / .0000 |
| 30 | .9929 | .8849 / .7388 | .0784 / .1713 |
| 31 | .9920 | .8732 / .7124 | .9437 / .4711 |
| 32 | .0639 | .8816 / .7340 | .0118 / .0000 |
| 33 | .9923 | .0671 / .0373 | .9432 / .4711 |
| 34 | .0413 | .8949 / .7645 | .9443 / .4711 |
| 35 | .9930 | .0218 / .0085 | .1894 / .0746 |
| 36 | .9931 | .8542 / .6919 | .9459 / .4981 |
| 37 | .9933 | .8890 / .7483 | .1173 / .1421 |
| 38 | .9922 | .0926 / .1124 | .9455 / .4977 |
| 39 | .0111 | .8713 / .6995 | .0518 / .0000 |
| 40 | .9929 | .0670 / .0550 | .9461 / .4977 |
| 41 | .0185 | .0337 / .0164 | .9451 / .4977 |
| 42 | .9926 | .8921 / .7576 | .0843 / .0000 |
| 43 | .0205 | .8321 / .7206 | .0295 / .1421 |
| 44 | .9933 | .4575 / .4297 | .0565 / .0000 |
| 45 | .9921 | .1246 / .0998 | .9443 / .4711 |
| 46 | .9931 | .8665 / .7206 | .9444 / .4711 |
| 47 | .1834 | .0208 / .0307 | .0363 / .0526 |

true splits:

| restart | a plain | b k/t merged | c four shared |
|---|---|---|---|
| 0 | .0035 | .0105 / .0279 | .0026 / .0000 |
| 1 | .9933 | .9152 / .7847 | .9457 / .4747 |
| 2 | .0017 | .9156 / .7847 | .9450 / .4747 |
| 3 | .9933 | .9156 / .7847 | .9450 / .4747 |
| 4 | .9933 | .9130 / .7847 | .9450 / .4747 |
| 5 | .9933 | .0096 / .0239 | .9450 / .4747 |
| 6 | .9933 | .9156 / .7847 | .9450 / .4747 |
| 7 | .0029 | .9156 / .7847 | .0021 / .0000 |
| 8 | .9931 | .9126 / .7763 | .9457 / .4747 |
| 9 | .9933 | .9152 / .7847 | .9450 / .4747 |
| 10 | .0012 | .9156 / .7847 | .9450 / .4747 |
| 11 | .0033 | .9156 / .7847 | .9457 / .4747 |
