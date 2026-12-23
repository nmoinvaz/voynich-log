# T1088: replay of T599

**supported**. The committed T599 script, rerun unchanged, writes all four output files byte-identical to
`results/t599/`, and every number compared in `t599.md` and row F674 matches. The verdict is again `refuted`.

Full replay, no subset. One process, `nice -n 10`, 4 s. No pool, no solver, no wrapper, no sed-patched copy.
Plan: `plan.md`, committed (5e88821c) before the run.

## Files

| File | Logged sha256 | Replayed sha256 | Match |
|---|---|---|---|
| `t599.json` | `45ca1131988cb1a1` | `45ca1131988cb1a1` | yes |
| `controls.json` | `47f3a222f69264e6` | `47f3a222f69264e6` | yes |
| `label_joins.tsv` | `7ce3f75bd2c66dc5` | `7ce3f75bd2c66dc5` | yes |
| `t599.svg` | `209329ec2d607cac` | `209329ec2d607cac` | yes |

Hashes are shortened here. Full ones are in `replay/texts.sha256`.

## Decisive numbers

| Number | Logged | Replayed | Match |
|---|---:|---:|---|
| Labels: tokens / one-offs / split | 964 / 623 / 334 | 964 / 623 / 334 | yes |
| Labels: J | 53.6% | 53.6% | yes |
| Labels: null median (95%) | 57.6% (53.1-61.9) | 57.6% (53.1-61.9) | yes |
| Labels: p | .963 | .963 | yes |
| First words: tokens / one-offs / split | 116 / 109 / 8 | 116 / 109 / 8 | yes |
| First words: J / null median / p | 7.3% / 49.5% / 1.000 | 7.3% / 49.5% / 1.000 | yes |
| Planted: replaced / J / p | 311 / 76.7% / .001 | 311 / 76.7% / .001 | yes |
| Calibration hits of 200, labels / first words | 16 / 10 | 16 / 10 | yes |
| Verdict | refuted | refuted | yes |

## All other numbers

`compare.tsv` holds 65 comparisons with 0 differences: the four files, the running-text and pool sizes, part
lengths, the 27 rows of commonest parts, the three sensitivity checks, the exploratory per-token and gallows
shares, the F674 wording and the verdict. "12 of 128 herbal pages were dropped" is not written by the script.
It was recounted with the script's own loader and matches. A number counts as matching when the replayed value,
formatted as in the text, appears verbatim in the text.

## Every compared item

One row per comparison, from `compare.tsv`. Cell separators of the source tables are written as `/`.

| Where | Logged | Replayed | Match |
|---|---|---|---|
| results/t599/t599.json | 45ca1131988cb1a1 | 45ca1131988cb1a1 | yes |
| results/t599/controls.json | 47f3a222f69264e6 | 47f3a222f69264e6 | yes |
| results/t599/label_joins.tsv | 7ce3f75bd2c66dc5 | 7ce3f75bd2c66dc5 | yes |
| results/t599/t599.svg | 209329ec2d607cac | 209329ec2d607cac | yes |
| t599.md | Labels' J is 53.6%, below the null median of 57.6% | Labels' J is 53.6%, below the null median of 57.6% | yes |
| t599.md | Herbal first words are at 7.3% against 49.5% | Herbal first words are at 7.3% against 49.5% | yes |
| t599.md | 311 of the label one-offs replaced by joins / J 76.7%, null 95% 53.1-61.9%, p .001 | 311 of the label one-offs replaced by joins / J 76.7%, null 95% 53.1-61.9%, p .001 | yes |
| t599.md | Calibration, label size (964) / 16 of 200 at p < .05 (8.0% | Calibration, label size (964) / 16 of 200 at p < .05 (8.0% | yes |
| t599.md | Calibration, first-word size (116) / 10 of 200 (5.0%) | Calibration, first-word size (116) / 10 of 200 (5.0%) | yes |
| t599.md | all running text (32,280 words, 865 common types) | all running text (32,280 words, 865 common types) | yes |
| t599.md | section H (10,542 words, 352 common types) | section H (10,542 words, 352 common types) | yes |
| t599.md | Labels / 964 / 623 / 334 / 53.6% / 57.6% / 53.1-61.9% / .963 | Labels / 964 / 623 / 334 / 53.6% / 57.6% / 53.1-61.9% / .963 | yes |
| t599.md | Herbal first words / 116 / 109 / 8 / 7.3% / 49.5% / 39.6-59.1% / 1.000 | Herbal first words / 116 / 109 / 8 / 7.3% / 49.5% / 39.6-59.1% / 1.000 | yes |
| t599.md | 32,280 / 5,669 / 2,465 / 43.5% | 32,280 / 5,669 / 2,465 / 43.5% | yes |
| t599.md | Labels / 2.85 / 2.70 / 2.78 / 4.65 / 4.32 / 5.55 | Labels / 2.85 / 2.70 / 2.78 / 4.65 / 4.32 / 5.55 | yes |
| t599.md | Herbal first words / 3.00 / 2.38 / 2.69 / 4.16 / 3.79 / 5.38 | Herbal first words / 3.00 / 2.38 / 2.69 / 4.16 / 3.79 / 5.38 | yes |
| t599.md parts | o / 46 / 38 / 8 / 40 | o / 46 / 38 / 8 / 40 | yes |
| t599.md parts | y / 40 / 16 / 24 / 69 | y / 40 / 16 / 24 / 69 | yes |
| t599.md parts | ol / 25 / 17 / 8 / 362 | ol / 25 / 17 / 8 / 362 | yes |
| t599.md parts | al / 24 / 6 / 18 / 137 | al / 24 / 6 / 18 / 137 | yes |
| t599.md parts | d / 21 / 12 / 9 / 16 | d / 21 / 12 / 9 / 16 | yes |
| t599.md parts | dy / 17 / 0 / 17 / 161 | dy / 17 / 0 / 17 / 161 | yes |
| t599.md parts | ar / 16 / 6 / 10 / 232 | ar / 16 / 6 / 10 / 232 | yes |
| t599.md parts | am / 14 / 0 / 14 / 48 | am / 14 / 0 / 14 / 48 | yes |
| t599.md parts | s / 14 / 4 / 10 / 174 | s / 14 / 4 / 10 / 174 | yes |
| t599.md parts | aiin / 10 / 1 / 9 / 285 | aiin / 10 / 1 / 9 / 285 | yes |
| t599.md parts | dal / 10 / 6 / 4 / 171 | dal / 10 / 6 / 4 / 171 | yes |
| t599.md parts | l / 9 / 5 / 4 / 39 | l / 9 / 5 / 4 / 39 | yes |
| t599.md parts | or / 9 / 7 / 2 / 252 | or / 9 / 7 / 2 / 252 | yes |
| t599.md parts | ot / 9 / 9 / 0 / 8 | ot / 9 / 9 / 0 / 8 | yes |
| t599.md parts | otal / 9 / 9 / 0 / 108 | otal / 9 / 9 / 0 / 108 | yes |
| t599.md parts | tol / 3 / 3 / 0 / 14 | tol / 3 / 3 / 0 / 14 | yes |
| t599.md parts | ksho / 2 / 2 / 0 / 7 | ksho / 2 / 2 / 0 / 7 | yes |
| t599.md parts | tar / 2 / 2 / 0 / 10 | tar / 2 / 2 / 0 / 10 | yes |
| t599.md parts | ar / 1 / 0 / 1 / 55 | ar / 1 / 0 / 1 / 55 | yes |
| t599.md parts | d / 1 / 0 / 1 / 14 | d / 1 / 0 / 1 / 14 | yes |
| t599.md parts | dshy / 1 / 0 / 1 / 7 | dshy / 1 / 0 / 1 / 7 | yes |
| t599.md parts | l / 1 / 0 / 1 / 6 | l / 1 / 0 / 1 / 6 | yes |
| t599.md parts | odaiin / 1 / 0 / 1 / 24 | odaiin / 1 / 0 / 1 / 24 | yes |
| t599.md parts | or / 1 / 0 / 1 / 101 | or / 1 / 0 / 1 / 101 | yes |
| t599.md parts | r / 1 / 0 / 1 / 26 | r / 1 / 0 / 1 / 26 | yes |
| t599.md parts | shor / 1 / 0 / 1 / 62 | shor / 1 / 0 / 1 / 62 | yes |
| t599.md parts | tor / 1 / 1 / 0 / 11 | tor / 1 / 1 / 0 / 11 | yes |
| t599.md | only 12 distinct parts | only 12 distinct parts | yes |
| t599.md checks | Null reweighted to the set's one-off lengths / 53.6%, 58.0%, .961 / 7.3%, 45.3%, 1.000 | Null reweighted to the set's one-off lengths / 53.6%, 58.0%, .961 / 7.3%, 45.3%, 1.000 | yes |
| t599.md checks | Only one-offs absent from the pool / 40.6%, 42.8%, .729 / 6.8%, 30.8%, 1.000 | Only one-offs absent from the pool / 40.6%, 42.8%, .729 / 6.8%, 30.8%, 1.000 | yes |
| t599.md checks | Commas split words / 60.4%, 68.9%, 1.000 / 16.8%, 54.7%, 1.000 | Commas split words / 60.4%, 68.9%, 1.000 / 16.8%, 54.7%, 1.000 | yes |
| t599.md | 34.6% of label tokens are one-off words that split | 34.6% of label tokens are one-off words that split | yes |
| t599.md | 27.7% (95% 24.9-30.4%) | 27.7% (95% 24.9-30.4%) | yes |
| t599.md | (64.6% of tokens against 48.0%) | (64.6% of tokens against 48.0%) | yes |
| t599.md | 96.6% of these words begin with a gallows (t k p f), against 8.0% | 96.6% of these words begin with a gallows (t k p f), against 8.0% | yes |
| t599.md | 12 of 128 herbal pages were dropped | 12 of 128 herbal pages were dropped | yes |
| findings.csv F674 | 53.6% cut into two common running-text words | 53.6% cut into two common running-text words | yes |
| findings.csv F674 | median of 57.6% (95% 53.1-61.9, p .96) | median of 57.6% (95% 53.1-61.9, p .96) | yes |
| findings.csv F674 | only 7.3% against 49.5% | only 7.3% against 49.5% | yes |
| findings.csv F674 | (64.6% of tokens against 48.0%) | (64.6% of tokens against 48.0%) | yes |
| findings.csv F674 | (34.6% against 27.7%; exploratory) | (34.6% against 27.7%; exploratory) | yes |
| findings.csv F674 | labels 964 tokens, 623 one-off types, 334 joined | labels 964 tokens, 623 one-off types, 334 joined | yes |
| findings.csv F674 | herbal first words 116 tokens, 109 one-offs, 8 joined | herbal first words 116 tokens, 109 one-offs, 8 joined | yes |
| findings.csv F674 | parts average 2.8 glyphs in labels against 4.3-4.6 for common words | parts average 2.8 glyphs in labels against 4.3-4.6 for common words | yes |
| findings.csv F674 | commonest label parts o, y, ol, al, d | commonest label parts o, y, ol, al, d | yes |
| findings.csv F674 | planted joins J 76.7% (p .001) | planted joins J 76.7% (p .001) | yes |
| findings.csv F674 | calibration 8.0% at label size (the upper bound) and 5% at first-word size | calibration 8.0% at label size (the upper bound) and 5% at first-word size | yes |
| findings.csv F674 | 96.6% of herbal first words begin with a gallows (8.0% in section H) | 96.6% of herbal first words begin with a gallows (8.0% in section H) | yes |
| t599.md / F674 | refuted | refuted | yes |

## Commands

From the worktree. Both exited 0.

```sh
nice -n 10 gtimeout 900 uv run -q --no-project --with numpy python -I -B scripts/t599_name_syllables.py \
  ~/Source/voynich-research ~/Source/voynich-log/dl/bible /private/tmp/claude-501/t1088w \
  ~/Source/voynich-log/dl results/t1088/replay

nice -n 10 uv run -q --no-project --with numpy python -I -B scripts/t1088_check.py \
  . ~/Source/voynich-research ~/Source/voynich-log/dl
```

## Limits

This reruns the same code on the same data (ZL3b sha256 in `plan.md`). It shows the logged numbers reproduce,
not that the measure is right. It is not an independent reimplementation.
