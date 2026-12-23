# T1204: does T648 reproduce on a replay of its own scripts?

Issue #807. Plan: `plan.md`, committed (74eb35e3) before any run.

**Supported**, for the part T648's two scripts produce. `altered.md` and `key.csv` come out byte-identical.
The statement counts in F730 are hand judgments and were not replayed.

## Replayed by script (arm B, data as of c655afe2)

| Number or file | Logged | Replayed | Match |
|---|---|---|---|
| `control/altered.md` (blob c500edf3) | sha256 7d233ada636938a1 | 7d233ada636938a1 | byte-identical |
| `control/key.csv` (blob fe7e907b) | sha256 94bfe227a70e0d10 | 94bfe227a70e0d10 | byte-identical |
| Places the errors were drawn from | 707 | 331 + 38 + 58 + 280 = 707 | yes |
| Made-up errors planted | 10 | 10 | yes |
| Errors `t648_numbers.py` alone points at | 4: L39, L89, L222, L257 | the same 4 | yes |
| Errors that needed reading | the other 5 caught | L41, L218, L228, L255, L269 not pointed at | yes |

The four are the only lines that differ between the script's output on the original and on the altered copy.
L89 is listed for both, because the line cites nothing; only the listed number changes (2.16 to 1.51).

No replayed file with a saved original differs from it. The `t648_numbers.py` lists, the logs and
`recount.txt` have no saved original to compare.

The numbers T648 reports as logged nowhere (92, 96, 99, 35, 6.5, 1,391, 2,220, 3.97) all show as
`nowhere` in `replay/audit/numbers_structure.txt`. The acrostic's "3 bits" does not; a one-digit number
matches some stored value by chance. That part of the claim rests on T648's reading.

## Not replayable

No script produces these. They are T648's judgments:

- the class and weight of each statement in `audit.csv`;
- the wording in `corrections.csv` (and `corrections_used.csv`, its first-pass copy);
- `control/flags.csv`, and the call that 9 flags count, with no false flags;
- the reading of which statements change what a reader takes away.

## Tally of the hand-made files (`scripts/t1204_recount.py`, not a replay)

| Number | Logged | Recounted | Match |
|---|---:|---:|---|
| Statements | 236 | 236 | yes |
| Supported | 141 | 141 | yes |
| Overstated | 68 | 68 | yes |
| Outdated | 10 | 10 | yes |
| Number differs | 9 | 9 | yes |
| No source | 8 | 8 | yes |
| Needing a change | 95 | 95 | yes |
| Major / medium / minor | 13 / 51 / 31 | 13 / 51 / 31 | yes |
| Section table, 8 rows of 6 cells | README | `replay/recount.txt` | yes |
| Corrections | 111 | 111 | yes |
| Old texts occurring once at c655afe2 | 111 | 111 | yes |
| Overlapping old texts | 0 | 0 | yes |
| Flags counted | 9 of 10 | 9, each on a key line | yes |

F730's numbers agree with T648's files; no rounding differences.

## Current data (arm A, d3e2c01b)

- `t648_control.py` stops with exit 1, `ValueError: substring not found` (line 80). `corrections_used.csv`
  quotes STRUCTURE.md as it was before the corrections were applied, so this is expected. It is why arm B
  uses the audit's data.
- `t648_numbers.py` runs (exit 0). STRUCTURE.md has changed, so there is nothing to compare.

## One note on the record

`control/key.csv` was committed (464d3211, 01:07:53) before `control/flags.csv` (b41fb6b0, 01:09:50).
T648's README says the flags were committed before the key "was opened". Git cannot show when it was opened.
Both commits are on `agent/t648-structure-audit`; both files are unchanged since. T648 already says the same person made
and checked the errors.

## Commands

No patched copies and no wrapper: REPO is an argument, so the scripts ran unchanged (HEAD copies).
`t648_control.py` differs from its first committed version only in the path of the corrections file,
whose content is the same blob (b005e27e). Python standard library only; no `--with` packages.

`S=/private/tmp/claude-501/t1204`, `O=results/t1204/replay`,
`py` is `nice -n 10 uv run -q --no-project python -I -B`.

| Command | Exit |
|---|---:|
| `py scripts/t648_control.py . $O/current/altered.md $O/current/key.csv` | 1 |
| `py scripts/t648_numbers.py STRUCTURE.md .` | 0 |
| `git archive c655afe2 -- STRUCTURE.md findings.csv tasks.csv ':(glob)results/**/*.md' \| tar -x -C $S/snap` | 0 |
| `cp results/t648/control/corrections_used.csv $S/snap/results/t648/control/` | 0 |
| `py scripts/t648_control.py $S/snap $O/audit/altered.md $O/audit/key.csv` | 0 |
| `py scripts/t648_numbers.py $S/snap/STRUCTURE.md $S/snap` | 0 |
| `py scripts/t648_numbers.py $O/audit/altered.md $S/snap` | 0 |
| `py scripts/t1204_recount.py . $S/snap` | 0 |

The traceback in `replay/current/control.log` has the home directory rewritten to `~`.
