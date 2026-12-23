# T1236 plan: does T803 reproduce on a replay of its own script?

Base: origin/main at 121c208d. One script, `scripts/t803_audit.py`, unchanged, run through
`scripts/t1236_run.sh`, which builds a scratch root (the script takes the root as its argument
and writes `<root>/results/t803`). Standard library only, no seeds, no solver, no hash-order
dependence in any output. One process at nice 10, 600 s cap.

Expected run time: under 5 s per arm (parsing findings.csv alone takes 0.06 s). No subset.

## Arms (declared before any run)

| Arm | findings.csv | Cited files | Role |
|---|---|---|---|
| current | today's, unchanged | today's | the hypothesis as written |
| f894 | today's rows, cut after F894 | today's | the finding's stated scope, F705 to F894 |
| b02a3d4a | as committed with T803's results | as committed then | inputs of that commit |

Known from the input before any run: today's findings.csv has 88 `refuted` rows from F705 on
and 26 through F894. The script holds 26 hand-written records and stops if the sets differ, so
arm `current` is expected to exit 1 without output. That is the growth of the ledger, not a
changed number. The decisive scope is therefore arm `f894`. It cuts an input, not the script.

    sh scripts/t1236_run.sh current  <scratch>/current
    sh scripts/t1236_run.sh f894     <scratch>/f894
    sh scripts/t1236_run.sh b02a3d4a <scratch>/b02a3d4a
    python3 -I -B scripts/t1236_compare.py results/t803 results/t1236/replay/f894 results/t1236/replay/b02a3d4a

## Compared

* audit.csv and counts.csv, byte for byte and cell by cell.
* README.md counts table, per-item table and cited file:line, against the replayed files.
* README.md prose numbers and the F905 row, by hand against the cited lines.

Decisive: the class counts and members (26 items; 14, 2, 3, 1, 0, 5, 1) and the numbers F905
states. Verdict by the issue's rule.

## Amendment 1, after the first run of the three arms

* Arm `f894` stopped on `missing file tasks.csv`: the script also cites that root file and the
  wrapper did not link it (`replay/f894-try1.log`; its partial audit.csv was discarded). The
  wrapper now links it. `b02a3d4a` extracts it too.
* Arm `b02a3d4a` stopped because the findings.csv of that commit already holds a later
  refutation, F900. New arm `b02a3d4a-f894`: the same inputs, findings.csv cut after F894.
