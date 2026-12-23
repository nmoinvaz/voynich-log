# T1415: recount of T252 (rare words as two common words)

**Verdict: supported.** Under the reviewed code's convention all 20 deciding checks pass.
The blind counts did not match. Three loader steps that T252's report and task row leave
unstated account for the whole gap.

## Values

| Value | T252 | Recount, code's convention | Recount, blind |
|---|---:|---:|---:|
| A one-use types | 2,199 | 2,199 | 2,296 |
| A split share | 33.2% | 33.2% | 31.8% |
| B one-use types | 3,229 | 3,229 | 3,314 |
| B split share | 41.2% | 41.2% | 40.3% |

- Margins over the German hybrid as printed: +27.8 (A) and +31.9 (B) points. Both calls follow.
- All 12 example words in the report are one-use types that split. They are the six splitting types
  with the most glyphs, ties by first use, and both rows reproduce in printed order.
- F252's "a third" and "two-fifths" fit, and o, s, y, ol and or are each used 5 or more times in A and B.
- German hybrid and Latin values were not recomputed. They are taken as printed.

The verdict covers the numbers, not the reading of them. F267 already found that most of the share
comes from parts shorter than 3 glyphs.

## Unstated steps

Each row changes one step from the code's convention. Values are one-use types and split share.

| Step | Code | Changed to | A | B |
|---|---|---|---:|---:|
| (none) | | | 2,199, 33.2% | 3,229, 41.2% |
| Characters in a word | only a-z; `@NNN;`, apostrophe and capital words dropped | drop only `?` words (blind) | 2,296, 31.8% | 3,314, 40.1% |
| `<~>` | deleted, so its sides join | word break (blind) | 2,199, 33.2% | 3,225, 41.3% |
| Rosettes page fRos (`$L=B`) | skipped by the page pattern | kept in B (blind) | 2,199, 33.2% | 3,233, 41.3% |
| Loci | paragraph loci only | all loci | 2,325, 33.2% | 3,296, 42.0% |
| Comma | splits words | joins | 2,550, 30.7% | 3,853, 35.5% |
| Braced letters | kept | deleted | 2,133, 35.7% | 3,179, 42.3% |
| Alternate readings | first | last | 2,203, 33.9% | 3,217, 41.2% |
| Glyph units | `ch sh cth ckh cph cfh` are one glyph | any character | 2,199, 33.2% | 3,229, 41.2% |
| Two parts the same type | allowed | not allowed | 2,199, 33.1% | 3,229, 41.1% |

The calls hold in every row: the lowest margin is +25.3 points in A (30.7 - 5.4) and
+26.2 in B (35.5 - 9.3).

## Loader

The committed `zl_lines` (scripts/t130_133.py:9) keeps braced letters. F885 dates that change to T155,
before T252, so it is the loader T252 ran with, and the logged values reproduce under it.
Deleting braced letters does not reproduce them.

## Text notes on T252

1. findings.csv:253 (F252): "This, not reading slips, is why the Voynich's rare words sort far from
   their neighbors". T252 counts splits only. It tests neither reading slips nor how words sort.
2. results/t252.md:5 does not say that the examples are the longest splitting types, so they are not
   typical ones.
3. results/t252.md:3 and the task row name no text loci, word filter or glyph unit.

## Independence

- plan.md and the blind counts (07a3d173) were pushed before t252_joins.py or its imports were opened.
- A ledger search for "T252" and "F252" printed other rows before the plan. plan.md lists them.
- In earlier tasks this runner read several scripts, listed in plan.md, including vx.py. vx.py is one of
  T252's imports: `zl_lines` takes its glyph pattern from it, and `vx.lines` has the same a-z word
  filter. None of their text was in this session, and the blind parse used neither that filter nor
  the fRos skip.

## Commands

From the worktree root, with `D=~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`:

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1415_recount.py $D results/t1415/recount.json > results/t1415/run.log` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1415_judge.py $D results/t1415 >> results/t1415/run.log` | 0 |
| both again into a new `mktemp -d` folder | 0, 0 |
| `cmp` of recount.json, judge.json, checks.csv, unstated.csv and run.log | 0 each |

Run on macOS with Python 3.14.10. The issue names surface-laptop-4 and Python 3.10.
