# T776: is the rest of a line-initial ch/sh word drawn like an ordinary word? (issue #379, exploratory)

## Answer

Yes. In both deciding readings the rest R of a line-initial `ch`/`sh` word is more common as a mid-line word than the rest of a
mid-line `ch`/`sh` word of the same prefix, length and whole-word frequency (ZL3b D +0.749, IT2a D +0.790, intervals above 0).
Both gates passed, so the call is **prefix**: the line-start stroke behaves as added to an ordinary word, not as a whole word
drawn from the `ch`/`sh` lexicon. GC2a agrees (+0.729). Exploratory: T379 used every page.

## Acceptance

| Item | Result |
|---|---|
| plan.md with unit counts per stratum and both gates, committed before any observed D | `21e07f90`, fixed in the next commit; gates `2005d2de`, scores after |
| Gate (a) prefix plant called prefix, 16 of 20 | ZL3b 20, IT2a 20, GC2a 20 |
| Gate (b) lexical plant called lexical 16 of 20, prefix at most 4 | ZL3b 19 (0 prefix, 1 below), IT2a 19 (0, 1), GC2a 20 (0, 0) |
| Report with every table | `tables.md`, this file |
| One SVG | `t776.svg` |
| Rule | unchanged from the issue; no amendment |

## D, A and B pooled (decides)

D is the line-start-weighted mean over prefix x length x f(chR) strata of mean log(1 + f(R)) at line start minus mid-line.
95% interval from 2,000 page bootstraps, Random(776).

| Reading | Line-start units (in included strata) | D | 95% interval | Call |
|---|---:|---:|---|---|
| ZL3b | 320 (316) | +0.749 | +0.518 to +0.933 | prefix |
| IT2a | 311 (307) | +0.790 | +0.576 to +0.983 | prefix |
| GC2a (beside) | 302 (297) | +0.729 | +0.510 to +0.912 | prefix |

Plant means for scale: prefix plant D +2.31, +2.30 and +2.27; lexical plant D -0.05, -0.06 and -0.07 (ZL3b, IT2a, GC2a).
The observed D is about a third of a full prefix plant, so line-start words are not all built as prefix plus ordinary word. The
call is about direction, not share.

## Beside (post hoc where marked)

| Reading | Section | D | 95% interval | T379's 0/1 rest-is-a-word, same strata |
|---|---|---:|---|---|
| ZL3b | A | +0.769 | +0.598 to +0.931 | +0.137 (+0.096 to +0.180) |
| ZL3b | B | +0.508 | +0.135 to +0.914 | +0.033 (-0.042 to +0.123) |
| IT2a | A | +0.822 | +0.647 to +1.015 | +0.226 (+0.177 to +0.272) |
| IT2a | B | +0.530 | +0.196 to +0.924 | +0.063 (-0.021 to +0.161) |
| GC2a | A | +0.795 | +0.589 to +0.908 | +0.103 (+0.050 to +0.146) |
| GC2a | B | +0.508 | +0.160 to +0.898 | +0.025 (-0.020 to +0.093) |

* A and B are post hoc and carry no gate. B's interval is wide but stays above 0 on the frequency measure in all three readings.
* The old 0/1 measure on these strata is smaller than T379's unmatched +22 points (F392) and in B holds 0, as F392 had for `ch` in B.
  The frequency measure sees B where the 0/1 measure does not.
* Parts of the strata (post hoc, `tables.md`): `sh` is +0.94, +0.98 and +0.83 in A+B; `ch` is +0.49, +0.53 and +0.58. In B alone `ch` holds 0
  (D -0.25, -0.14, -0.02) and `sh` stays high (+1.02, +0.98, +0.87). That matches F392's `ch` B -.06. The f(chR) 20+ and under-20 parts
  both lie above 0 in A+B for ZL3b, IT2a and GC2a.

## What did not change

Nothing here disagrees with repo text. F392's rest-is-a-word gap (78% vs 56%) is now shown to hold for how common R is, not just whether
it exists, at equal length and whole-word frequency.

## What ran

| Step | Exit |
|---|---|
| `t776_run.sh fixture` and seven mutations (each fails the fixture as it must) | 0 and failing |
| `t776_run.sh count` | 0 |
| `t776_run.sh gate ZL3b / IT2a / GC2a` | 0, 0, 0 |
| `t776_run.sh score ZL3b / IT2a / GC2a` | 0, 0, 0 (rerun once after adding the post hoc strata splits; D values identical) |
| `t776_run.sh report`, `t776_graph.py` | 0, 0 |

Files: `plan.md`, `tables.md`, `count.json`, `gate_*.json`, `score_*.json`, `*.log`, `t776.svg`; code in `scripts/t776_prefix.py`,
`scripts/t776_run.sh`, `scripts/t776_graph.py`.

## Recommended tasks

1. Test whether R at line start also matches mid-line R in its right-hand neighbor context, to separate "ordinary word plus stroke" from "ordinary word chosen first, stroke chosen second".
2. Repeat on the line-initial `qo` and `d` prefixes with the same gates, to see whether the prefix call is specific to `ch`/`sh`.
3. Split the `sh` line-start units by what follows on the line, since `sh` carries most of the effect in B.
