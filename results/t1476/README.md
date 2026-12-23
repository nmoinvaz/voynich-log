# T1476: independent recount of T419a (issue #1079)

**Verdict: refuted under the frozen tolerance rule.** Two deciding values fall outside their
tolerance. Both are tail percentiles of 200 draws on a coarse grid. No pass/fail gate, control
outcome or verdict changes.

| value | T419a | recount | tolerance | report line |
|---|---:|---:|---:|---:|
| IT2a `x` (n=25) mark D, 5th percentile | .68 | .72 | .023 | 16 |
| ZL `j` (n=10) letter S*, 95th percentile | 1.00 | .90 | .049 | 12 |

The ZL `j` value is also the upper end of "95th percentile .81-1.00" (line 65), which is the third
failing deciding row in checks.csv.

The failures show a tolerance that was too tight, not a wrong table. It was not changed. The plan
took a bootstrap SE for percentiles, which is near zero when one token moves the value by .04 or .10.

- Run after the results (exploratory, seeds.csv): over 40 other seeds, the recount gives .68 for IT2a
  `x` in 36 and .72 in 4. It gives .90 for ZL `j` in 37 and 1.00 in 3.
- T419a's own script, run after the push, reproduces every table in its report exactly. Only the
  hand-written "Reading" section is absent from its output.
- The plan applied the pooled SE for values at 0 or 1 to the named share only. Applied to the 1.00
  percentile it would pass ZL `j`. IT2a `x` would still fail.

## What matched

- All 10 cells: n, planted-slip naming share, the other 14 mean and percentile values, FAIL.
- Control outcome FAIL and verdict control-failed. All 10 cells miss the 80% naming bar.
- F457: 56-60%, 57-71%, all 10 cells.
- Exploratory: the whole Voynich table, the under-10 table and the alignment and placement table
  match exactly. So do g word-final 91-95% and line-last 80%, g read as m in 25 of 69 (agrees 33),
  b word-final and after e in 15 of 15 and read as n in 5 of 9, x in B only with 69-82% agreement,
  and lone c word-first 46-54%.

checks.csv: 297 rows, 124 deciding, 4 failing (3 deciding, 1 exploratory).

## Blind pass

scripts/t1476_count.py and blind.json were pushed before any T419 code was opened, apart from the
module docstring (needed for the decision rule). All cells failed and every glyph read "own sign",
as in T419a. Token counts differed (ZL g 121, c 110, h 206) because the report does not say that
pages without a Currier language are dropped. Unstated steps and their effects: unstated.csv and
variants.csv.

## Text slips

1. results/t419a/t419a.md:69, "(all words 11-12%)". The .12 and .11 are shares of glyph tokens in a
   line's last word. The share of words that are line-last is 11.8% and 11.9%, so 12% in both. The
   table baselines at lines 50-59 are glyph-weighted too and are not labelled
   (scripts/t419a_rare_glyphs.py:117-122).
2. results/t419a/t419a.md:72, "most come from ZL ligatures". True of ZL (92 of 94 c, 180 of 183 h).
   The sentence follows ranges covering both transcriptions, and IT2a's 115 c and 162 h come from
   none.
3. scripts/t419a_rare_glyphs.py:8, "the 20 common units (>= 200 tokens)". IT2a has 21; the code
   drops cph.

## What ran

From the worktree root, Python 3.14.7, standard library, one process at nice 10.
D = ~/Source/voynich-log/dl.

| command | exit |
|---|---:|
| `python3.14 -B -I scripts/t1476_count.py D results/t1476/blind.json` | 0 |
| `python3.14 -B -I scripts/t1476_judge.py D results/t1476` | 0 |
| `python3.14 -B -I scripts/t1476_seeds.py D results/t1476` | 0 |
| `env PYTHONHASHSEED=0 python3.14 -B -s scripts/t419a_rare_glyphs.py <repo> x x x <scratch>/t419a.md` | 0 |

The three recount scripts were each run twice; their outputs compared identical with cmp. `<repo>`
holds the two IVTFF files under voynich_20261028/data, identical to those in D. No recounted value
depends on set order.
