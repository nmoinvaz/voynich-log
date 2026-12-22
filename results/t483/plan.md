# T483 plan: record repairs

Record keeping only. No verdict is changed and nothing is decoded.

## Corrections

- `corrections.csv` holds one row per changed cell. `old` is the value on main at 61819e4.
- A value is filled only from a file in the repo, a commit, another finding, or a run whose code and output are kept.
- Where the record shows nothing, the cell says "not recorded" and no value is made up.
- A finding's text and verdict stay as they are. Caveats are appended.

## How complete is the audit's list?

Fixed before drawing the sample:

- Population: findings outside F001-F041 that no defect in issue 99 or the review names.
- Sample: 15, drawn with `random.Random(483).sample(sorted(ids), 15)`.
- Defects counted per finding:
  1. `result_file` empty, or a path that does not exist in the repo;
  2. the task's `script` empty, or no such file in the repo;
  3. `controls` empty, with a further check of whether the result file or rule shows a control;
  4. a key number in the finding that the result file does not show.
- The rate is reported with an exact 95% interval. Defects 1-3 are also counted mechanically over all findings.

## Hash-seed check of `t156_161.py`

Run the drift part under PYTHONHASHSEED 0-4 and report the range of rho and of the shuffled baseline.
Then run the proposed sorted version under the same seeds. It should give one value.
