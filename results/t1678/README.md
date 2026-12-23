# T1678: does the twin lean change from paragraph to paragraph within a page?

**Verdict: supported.** With each page's own lean held, the paragraphs of a page lean differently. In
`IT2a` the mean z² over 532 paragraph x pair cells is 1.277, and none of 10,000 permutations reached
it (p = .0001). This does not by itself show a state set afresh at each paragraph. See the limits
below.

## Deciding values (`IT2a`)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Forecast: planted copies above the null 99th percentile | 996 of 1,000 | at least 970 | yes |
| Positive control: planted copies above the null 99th percentile | 20 of 20 | at least 18 | yes |
| p of the mean z² | .0001 (0 of 10,000) | < .01 supported, > .05 refuted | supported |

## Gates and arms (not deciding for `GC2a` or the unplanted arm)

| Value | `IT2a` | `GC2a` |
|---|---:|---:|
| Forecast, of 1,000 | 996 | 997 |
| Positive control, of 20 | 20 | 20 |
| Unplanted null arm above the 99th percentile, of 20 | 2 | 1 |
| Null: median mean z² | 0.999 | 0.999 |
| Null: 99th percentile | 1.140 | 1.130 |
| Null: largest | 1.216 | 1.231 |
| Planted copies: lowest | 1.102 | 1.111 |
| Planted copies: median | 1.337 | 1.317 |
| Planted copies: highest | 1.565 | 1.546 |
| Observed | 1.277 | 1.271 |

The unplanted arm expects .2 copies of 20 above the 99th percentile, and `IT2a` got 2. The arm is the
null's own redeal under another seed. At a 1% rate, 2 or more of 20 has probability .017.

The observed excess over the null is a little smaller than that of the median planted copy, in both
files.

## Counts

| Count | `IT2a` | `GC2a` | T1671 `IT2a` |
|---|---:|---:|---:|
| Paragraph x pair cells | 532 | 596 | 29 |
| Pages holding them | 62 | 62 | 16 |
| Paragraphs holding them | 289 | 318 | 18 |
| Twin memberships in cells | 6,940 | 7,238 | 1,044 |
| Twin memberships in strata | 14,092 | 14,697 | 14,092 |

## Groups (not deciding)

| Group | `IT2a` cells | `IT2a` mean z² | `IT2a` p | `GC2a` cells | `GC2a` mean z² | `GC2a` p |
|---|---:|---:|---:|---:|---:|---:|
| all | 532 | 1.277 | .0001 | 596 | 1.271 | .0001 |
| ch / sh | 149 | 1.115 | .159 | 187 | 1.286 | .0032 |
| o / qo | 211 | 1.365 | .0005 | 241 | 1.256 | .0026 |
| t / k | 172 | 1.310 | .0023 | 168 | 1.278 | .0052 |
| Currier A | 28 | 1.467 | .057 | 29 | 1.307 | .132 |
| Currier B | 504 | 1.267 | .0001 | 567 | 1.270 | .0001 |
| first paragraph | 86 | 1.224 | .057 | 85 | 1.358 | .0079 |
| later paragraphs | 446 | 1.288 | .0001 | 511 | 1.257 | .0001 |

* Nearly all cells are Currier B. Currier A has too few to say much.
* `ch`/`sh` does not clear p of .05 in `IT2a`, and clears .01 in `GC2a`.
* The first-paragraph group is small. Its mean z² is close to the later paragraphs' in `IT2a`.

## Limits

* **A gradual drift would also pass.** The issue sets a state set afresh at each paragraph against one
  held through the page. The test only shows that one constant page lean does not fit. A state held
  through the sitting that drifts down the page would make its paragraphs differ too.
* A lean that lasts a few lines would also pass. T1673 asks about lines beyond the paragraph.
* The null does not hold the neighbor words, so a paragraph's vocabulary may act through them.
* A paragraph's first line is not held apart.
* The pairs share words, and the null permutes each pair on its own. The pooled null spread may be too
  narrow. The per-pair values are free of that, but are not independent of each other.

## Where the task or the plan was wrong

* The branch is based on `runs/i1274-t1671`, not `origin/main` as the issue says, on the coordinator's
  instruction.
* The issue frames the two outcomes as a lean set at each paragraph against one held through the page.
  Those are not the only two. See the first limit.

No step of the plan had to change.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python
3.10, standard library, `nice -n 10` (Windows below-normal priority), one process.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python -B -s scripts/t1678.py check` (self-test) | ac67ab30 | 0 |
| `bash scripts/t1678_phase.sh cells DL` | 4b671cb5 | 0, 0 |
| `bash scripts/t1678_phase.sh forecast DL` | 6d2dc9f3 | 0, 0 |
| `bash scripts/t1678_phase.sh control DL` | 69225d19 | 0, 0 |
| `bash scripts/t1678_phase.sh score DL` | b6a5c89b | 0, 0 |
| `bash scripts/t1678_repeat.sh DL <scratch>` | this one | 0 |

The repeat made the 10 JSON files again under `PYTHONHASHSEED=1`, after a first run under 0.
All were byte-identical to the committed files. See [repeat.log](repeat.log).

## Files

* `plan.md`: the rule, committed before any value it judges.
* `cells_*.json`: tokens and V per paragraph and pair.
* `forecast_*.json`: the power gate.
* `control_*.json`, `null_arm_*.json`: the planted and unplanted arms.
* `score_*.json`: p per group and z per cell.
* `repeat.log`: the repeat's exit codes and comparisons.
