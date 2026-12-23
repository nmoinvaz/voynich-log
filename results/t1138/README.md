# T1138 · Replay of T714

**Supported.** T714's committed scripts, rerun unchanged, give a `tables.md` and a `t714.svg`
byte-identical to the committed files. The call is again mixed. Full replay, no subset.

One disagreement is in the text, not the computation. F810 gives the B "other" interval as
+.008 to +.039 (`findings.csv:811`). The computed lower end is +0.007479
(`results/t714/tables.md`, Paired GC minus ZL, B differ other), which rounds to +.007.
F810 appears to have rounded the README's +0.0075 a second time (`results/t714/README.md`,
first table). The interval stays above zero, so no call changes.

## Runs

Base voynich-log 6582f934, research data 816e49d8, numpy 2.5.5, Python 3.14.7, one thread.
[Commands](plan.md) · [Exit log](replay/run.log)

| Command | Exit | Result |
| --- | --- | --- |
| `t714_glyphs.py` (319 s) | 0 | T709 and T713 byte checks pass inside the run |
| `cmp` of `tables.md` | 0 | identical |
| `t1138_t714_graph.py` | 0 | `t714.svg` identical (`diff` silent) |
| `--mutate=tie`, `end`, `tables`, `glyph`, `order`, `zero` | 1 each | each fails at its own check |
| `t1138_check.py` | 0 | one mismatch, above |

`scripts/t1138_t714_graph.py` is `t714_graph.py` with the results folder changed to
`results/t1138/replay`. No other old script was copied or changed.

## Compared numbers

Every cell of `tables.md` is covered by the byte comparison. The numbers quoted in the T714
README and F810 are below. "Logged" is checked at its own precision.

| Source | Number | Logged | Replayed | Match |
| --- | --- | --- | --- | --- |
| README | B differ identical estimate | +0.0169 | +0.016892 | yes |
| README | B differ identical low | +0.0084 | +0.008355 | yes |
| README | B differ identical high | +0.0282 | +0.028173 | yes |
| README | B differ other estimate | +0.0205 | +0.020549 | yes |
| README | B differ other low | +0.0075 | +0.007479 | yes |
| README | B differ other high | +0.0391 | +0.039052 | yes |
| README | B differ other−identical estimate | +0.0037 | +0.003656 | yes |
| README | B differ other−identical low | -0.0146 | -0.014571 | yes |
| README | B differ other−identical high | +0.0254 | +0.025435 | yes |
| README | B differ different estimate | +0.0206 | +0.020595 | yes |
| README | B differ different low | +0.0019 | +0.001880 | yes |
| README | B differ different high | +0.0461 | +0.046103 | yes |
| README | B differ different−identical estimate | +0.0037 | +0.003702 | yes |
| README | B differ different−identical low | -0.0197 | -0.019675 | yes |
| README | B differ different−identical high | +0.0314 | +0.031362 | yes |
| README | A differ other−identical estimate | +0.0564 | +0.056360 | yes |
| README | A differ other−identical low | +0.0032 | +0.003221 | yes |
| README | A differ other−identical high | +0.1171 | +0.117052 | yes |
| README | A differ different−identical estimate | +0.0062 | +0.006241 | yes |
| README | A differ different−identical low | -0.0773 | -0.077317 | yes |
| README | A differ different−identical high | +0.1043 | +0.104319 | yes |
| F810 | B differ identical estimate | +.017 | +0.016892 | yes |
| F810 | B differ identical low | +.008 | +0.008355 | yes |
| F810 | B differ identical high | +.028 | +0.028173 | yes |
| F810 | B differ other estimate | +.021 | +0.020549 | yes |
| F810 | B differ other low | +.008 | +0.007479 | no |
| F810 | B differ other high | +.039 | +0.039052 | yes |
| F810 | B differ other−identical estimate | +.004 | +0.003656 | yes |
| F810 | B differ other−identical low | -.015 | -0.014571 | yes |
| F810 | B differ other−identical high | +.025 | +0.025435 | yes |
| F810 | B differ different estimate | +.021 | +0.020595 | yes |
| F810 | B differ different low | +.002 | +0.001880 | yes |
| F810 | B differ different high | +.046 | +0.046103 | yes |
| F810 | B differ different−identical estimate | +.004 | +0.003702 | yes |
| F810 | B differ different−identical low | -.020 | -0.019675 | yes |
| F810 | B differ different−identical high | +.031 | +0.031362 | yes |
| F810 | A other−identical estimate | +.056 | +0.056360 | yes |
| F810 | A other−identical low | +.003 | +0.003221 | yes |
| F810 | A other−identical high | +.117 | +0.117052 | yes |
| F810 | A readable gap estimate | +.006 | +0.006241 | yes |
| README, F810 | B differ lines, identical | 719 | 719 | yes |
| README, F810 | B differ lines, other | 637 | 637 | yes |
| README | B differ lines, readable | 415 | 415 | yes |
| README | B differ finals, r to s | 15 | 15 | yes |
| README | B differ finals, s to r | 15 | 15 | yes |
| README | B differ finals, y to o | 8 | 8 | yes |
| README | B differ finals, other pairs | 28 | 28 | yes |
| README | B differ finals, all changes | 66 | 66 | yes |
| README, F810 | B agree identical interval holds 0 | yes | -0.002223 to 0.004423 | yes |
| README, F810 | B agree other interval holds 0 | yes | -0.009097 to 0.021719 | yes |
| README, F810 | decision | mixed | mixed | yes |

Mismatches: 1
