# T839 plan

Written before any check ran. Review only: scripts/t829_* are not edited. Checks live in scripts/t839_check.py.

## Hypothesis

T829's held exchange keeps every moved word's page, first glyph, paragraph-first status and last glyph.
Its statistic matches T806's. Its junction-only plant changes only the junction. So F923 rests on correct code.

## Inputs

| Text | File | sha256 |
|---|---|---|
| ZL | dl/ivtff/ZL3b-n.txt | `bf5b6d4a...ccafc` (matches T829's plan) |
| IT2a | dl/ivtff/IT2a-n.txt | `7f27a8b0...6fb5` (matches T829's plan) |

Loader: `t806_tie.load`. Readings: ZL and IT2a, Currier B (the F923 reading) and A (reported beside).

## Checks

| Id | Check | Pass |
|---|---|---|
| a1 | 20 held draws per reading from `Random(839)`: each draw is a permutation; each moved word keeps page, first glyph, paragraph-first line and last glyph | zero violations |
| a2 | Rebuild every line with the moved words and compare every adjacent last-glyph / first-glyph pair with the original text, over all words including ineligible ones | zero changed junctions |
| a3 | A word's length, tokens and slot stay paired (x[draw] is len of tokens[draw]) | zero mismatches |
| b1 | `t806_tie.brute` (a second loop) on T806's own free draws equals `t.test` for E1, E2, E3, D | max diff < 1e-9 |
| b2 | A fresh loop of mine (not `brute`) for E1, E2, E3, D on the held draws equals `held_test` output | max diff < 1e-9 |
| b3 | Free E1-E3, D on T806's units equal `results/t806/score.json` | diff < 1e-9 |
| b4 | Held test uses the same function, pairs, residuals and null as the free one; only cells differ | by reading and by b2 |
| c1 | A re-implementation of the junction plant, written from the plan's spec and keyed by glyph, reproduces `chain()` output bit for bit under one seed | identical |
| c2 | The odds use only the last glyph before and the first glyph of the candidate; spot-check that swapping the previous word for another with the same last glyph leaves the drawn word unchanged | identical |
| c3 | Descriptive: what else the plant changes (page word multiset, first and last glyph shares, length mean) | reported, not pass or fail |
| d | Rerun of `score` into results/t839/rerun, with T829's stored gate and placebo json copied in | reproduces results/t829/score.json |

Failure case: any item that does not hold, shown with file:line and the first concrete slot or number.

## Decision rule

* supported: every pass-or-fail check passes.
* refuted: any pass-or-fail check fails with a concrete failing case.
* undecided: a check cannot run.

c3 and conceptual notes do not decide the verdict. Anything added after seeing results is labeled exploratory.

## What would favor the hypothesis over the strongest alternative

The alternative is that the held exchange leaks a junction (for example, by a key that drops the last glyph, or tail=0 slicing `w[-0:]`) or that the plant changes more than the junction. A leak would show in a1 or a2 as a moved word with a different last or first glyph. A plant leak would show in c1 and c2.

## Limits

The run script's data path (`$HOME/Source/voynich-log/dl/ivtff`) and its `uv` call do not exist on this sprite. The rerun calls the python entry point directly with `~/w442/dl/ivtff`. The gate (200 runs per arm) is not rerun; its stored json is reused. A gate rerun is out of scope for 1 h.
