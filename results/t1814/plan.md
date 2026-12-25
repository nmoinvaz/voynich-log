## T1814 plan: which harder ciphers the Gibbs decipherer reads blind (issue #1422)

Written and pushed before any value it reports. A build task: no verdict. No benchmark target and no manuscript text is solved.

### Ciphers

All three are the first 23,000 Naibbe words (voynich-research `controls/`), read by T420's `parse`. The true letters do not change between them.

| Cipher | Build | Extra score |
|---|---|---|
| (a) plain | T420's units as parsed. T469's `original` arm is this word sequence | none |
| (b) k and t merged | T469's `arm_words("undone", "kt")` (`scripts/t469_decode.py`) | tokens of merged units |
| (c) four shared units | T473's `shared` arm: `shared_pairs` from `origin/runs/i89-t473` (`0f4ed992f`), each pair's second unit rewritten as its first | tokens of shared units |

- **Merged unit:** a unit (role, glyphs) of (b) that stands for two or more different units of (a) in the text.
- **Shared unit:** a first unit of one of the four pairs.
- T469's builder reads ZL3b line lengths and paragraph starts to cut Naibbe into lines. No Voynich word enters a cipher.
- The T1806 benchmark holds none of these: it is not opened.

### Solver

`gibbs_t1801` at main (`e14541c1`), built on each sprite with `cargo build --release`. Round 2's settings: T0 5, 1,000 annealing sweeps, 200 sweeps at temperature 1, up to 50 argmax sweeps, 10 swap proposals per unit in use. Letter model: the Latin Bible after its first 30,000 words.

| Mode | Splits | Restarts per cipher |
|---|---|---:|
| blind | every cut of a word into at most two parts, prior .5 | 48 |
| true | the cipher's own units given | 12 |

The issue asks for at least 24 and 8. More are run because sprites are idle and T1801 saw 1 blind success in 12.

- **Restart seed:** `t1801_run.restart_seed("t1814-{cipher}-{mode}", 0, r)`, r from 0.
- **Result:** per cipher and mode, the restart with the highest joint. Truth never picks.

### Scores, per restart

| Value | Definition |
|---|---|
| Letters recovered | T587's (`t610_solve.score`, `acc_all`): right letter in a word split as the cipher split it; `j`=`i`, `v`=`u` |
| Merged or shared tokens | the same count over the tokens of merged or shared units only |
| Split match | share of words split as the cipher did |
| Joint | as the binary reports it |
| CPU seconds | user + system time of the solve on the sprite, up to 7 solves on 8 vCPUs |

Per cipher and mode: the result's scores, and the share of restarts with letters recovered >= .5.

### Controls

The positive control runs first and is committed before any cipher is solved. It uses the T580 tune cipher, already read in T1801.

| Control | Pass bar |
|---|---|
| True splits, T1801's 12 check 3 restarts (seeds 3 to 5, four each), on a sprite | highest joint recovers >= .90 (T1801's bar) |
| Sprite binary scores the stored blind state `states/blind_seed5.txt` | joint within 1e-6 relative of the stored joint |

If either fails, the task reports `control-failed` and no cipher is solved.

Reported beside them, with no bar: whether the 12 joints and the blind seed 5 restart 0 state match T1801's (arm64 macOS) byte for byte on x86 Linux.

No negative control: nothing is judged. Each cipher's chance level (share of the commonest letter) is reported instead.

### Diagnostics, no bar

- **Ceiling:** letters recovered by giving each true unit its commonest letter. It shows what a one-letter key can reach on (b) and (c).
- **Reference from the truth:** T1801's `reference` state per cipher and mode, its joint as built and after argmax sweeps. A reference above the result means the search missed it. A result above the reference means the model prefers its own reading.

### Abstain

A cipher and mode with a failed or missing solve is reported as incomplete, with no share and no result. Nothing is rerun with new seeds or settings.

### Determinism

- Problem files are built under `PYTHONHASHSEED` 0 to 4 and must hash the same.
- Every solve runs twice, the second time on another sprite. Reports must be byte-identical; CPU seconds are excluded.
- Scoring runs twice. Outputs must be byte-identical.

### Stops

A control failure, a problem file that differs between hash seeds, or a solver error stops the run and is reported.
