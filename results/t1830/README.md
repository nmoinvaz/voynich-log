# T1830 ledger checks

**Build passed.** Each planted error produced one hit. The summary
exited 1. Both main runs matched the individual commands and each
other byte for byte. The live ledger has findings, so the correct
overall exit on that snapshot is also 1. No manuscript score applies.

## Use

```sh
nice -n 10 scripts/ledger_checks.sh
nice -n 10 scripts/ledger_checks.sh --offline
```

The summary prints a hit count and exit code per check. The highest
exit wins. A dash marks a skipped issue read. A question mark means
the check could not provide a count. Diagnostics go to standard error.
The history window uses `origin/main~50..origin/main` or all available
history on a shorter branch. Report mode retains the push count and
exits 0 on findings.

## Main at 5f7e5eb9

The comparison used a temporary checkout with the full tracked index
and the same ledger, document and check scripts as main.

| Check | Standalone hits | Summary hits | Exit in both |
|---|---:|---:|---:|
| Ledger | 10 | 10 | 1 |
| Structure | 26 | 26 | 1 |
| Issues | 407 | 407 | 1 |
| Push report | 4 | 4 | 0 |

The first standalone issue read counted 406 hits. Issue #1420 closed
while T1812 remained running in the pinned ledger. The next standalone
read differed only by that mismatch and its totals. Both summary runs
saw the updated count. Future issue reads can differ.

The partial clone lacked 15 historical file versions. The comparison
used the complete window after retrieving those objects in the temporary
checkout. Offline mode skips live issues and disables automatic history
downloads. Missing objects leave the push count unknown and exit 2.

## Controls

The first run caught a missing result, an unknown citation, an open
issue for a finished task and a blocked file at the start of the window.
A second blocked file just outside the window did not count. The controls
verified request counts and unchanged checkout files, refs and index
entries after each invocation.

| Control | Result | Exit |
|---|---|---:|
| Four plants | One hit each, push report exited 0 | 1 |
| Offline with plants | Issue check skipped, no request | 1 |
| Failed issue read | Count unknown, push check still ran | 2 |
| Push finding alone | One reported hit | 0 |
| Short clean history | No hits | 0 |
| Offline with complete main history | Same local counts | 1 |
| Offline with missing history | Push count unknown | 2 |

## Reproduce

Use a fresh scratch directory. Set `PY` and `PY39` to the interpreters
below and `BIN39` to the directory containing the latter. Run the
standalone commands from the same root and revision as the summary.
A nonzero exit from a check does not prevent running the next one.

```sh
d='<scratch>'
nice -n 10 "$PY" -B scripts/t1830_controls.py > "$d/controls1"
nice -n 10 env PATH="$BIN39:$PATH" "$PY39" -B scripts/t1830_controls.py > "$d/controls2"
nice -n 10 cmp "$d/controls1" "$d/controls2"
nice -n 10 "$PY" -B scripts/check_ledger.py
nice -n 10 "$PY" -B scripts/check_structure.py
nice -n 10 "$PY" -B scripts/check_issues.py
nice -n 10 "$PY" -B scripts/check_push.py --report origin/main~50..origin/main
nice -n 10 scripts/ledger_checks.sh > "$d/live1"
nice -n 10 env PATH="$BIN39:$PATH" scripts/ledger_checks.sh > "$d/live2"
nice -n 10 cmp "$d/live1" "$d/live2"
```

| Run | Control exit | Live summary exit |
|---|---:|---:|
| 3.14.3 | 0 | 1 |
| 3.9.6 | 0 | 1 |
| Byte comparison | 0 | 0 |
