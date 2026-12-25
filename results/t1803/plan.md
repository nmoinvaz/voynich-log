# T1803 hash seed check

Issue #1411 fixes the controls. The audit already identified the change at
3f923b2d. This checks whether the runner can reproduce that observation.

Run the same command serially with PYTHONHASHSEED set to 0, 1 and 2.
Compare stdout and each requested file separately, including line endings.
Report the first one-based line where any seed differs, including an early
end of file. Warn on -I or -E because either can disable the seed setting.

| Exit | Rule |
|---|---|
| 0 | All captured bytes match. |
| 1 | At least one output differs. |
| 2 | Abstain on invalid usage, failed execution or unreadable output. |

## Controls

Report the planted set iteration difference before running the historical
scripts. Stop if the set passes or its sorted counterpart differs. Also
check multiple files, missing bytes, ignored seeds and command failure.

| Historical revision | Expected stdout |
|---|---|
| 052a23b8 | At least one difference |
| 3f923b2d | Byte-identical |

Use the same local inputs for both snapshots. Repeat the controls and
compare reports and exit codes byte for byte. Accept only if both runs
meet every expectation. Abstain if inputs are missing or a check cannot
run. Draw no conclusion about the manuscript.
