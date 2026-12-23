# T1236: replay of T803

**Supported.** `scripts/t803_audit.py`, unchanged, rewrites `audit.csv` and `counts.csv` byte for
byte on the findings through F894. Every decisive number in `results/t803` and F905 matches.
It does not run on today's whole findings.csv (see below).

## Runs

Plan: [plan.md](plan.md). One process, nice 10, standard library only, no seeds, under 5 s each.
Output in `replay/`.

| Arm | Command | Exit | Result |
|---|---|---:|---|
| current | `sh scripts/t1236_run.sh current <scratch>/current` | 1 | `record set differs`, no output |
| f894, first try | `sh scripts/t1236_run.sh f894 <scratch>/f894` | 1 | wrapper fault: tasks.csv not linked |
| f894 | same, fixed wrapper | 0 | audit.csv and counts.csv byte-identical |
| b02a3d4a | `sh scripts/t1236_run.sh b02a3d4a <scratch>/b02a3d4a` | 1 | `record set differs: F900` |
| b02a3d4a-f894 | `sh scripts/t1236_run.sh b02a3d4a-f894 <scratch>/b02a3d4a-f894` | 0 | audit.csv and counts.csv byte-identical |
| compare | `python3 -I -B scripts/t1236_compare.py results/t803 results/t1236/replay/f894 results/t1236/replay/b02a3d4a-f894` | 0 | `replay/compare.txt` |

No replayed output file differs from the original. The first f894 try left a partial audit.csv
(header and 5 rows) that was discarded. `README.md` and `plan.md` in `results/t803` are written
by hand, so they were checked, not regenerated.

## Numbers

| Number | Logged | Replayed or found | Match |
|---|---|---|---|
| Items audited (F705 to F894) | 26 | 26 | yes |
| Class 5, backed | 14 | 14 | yes |
| Class 4, larger size or narrower scope (F772 F825) | 2 | 2 | yes |
| Class 2, gate failed (F711 F741 F791) | 3 | 3 | yes |
| Class 1, no gate (F759) | 1 | 1 | yes |
| Class 3, gate after the score | 0 | 0 | yes |
| Class 6, direct reading (F764 F776 F777 F792 F794) | 5 | 5 | yes |
| Class 7, premise from code (F890) | 1 | 1 | yes |
| Findings without a backing gate (classes 1, 2, 4) | 6 | 6 | yes |
| F711 oracle seeds at ceiling | 3 of 6 | 3 of 6 (`results/t610/notes.md:4`) | yes |
| F741 halves | untestable, undecided | `results/t458/t458.md:13-14` | yes |
| F741 floors C4, C6, bar | .740, .732, .75 | .740, .732, .75 (`t458.md:46`, `:48`) | yes |
| F772 Latin control | .46 | 46% (`results/t538/t423.md:18`) | yes |
| F772 Naibbe, controls solved | .907, 10 of 16 | .907, 10 of 16 (`t423.md:12`, `:60`) | yes |
| F791 poured Latin, bar | -3.39, -5.12 | -3.39, -5.12 (`t634.md:25`, `plan.md:73`) | yes |
| F825 fixed total, cut | 23, 22 | 23, 22 (`results/t737/gate_ZL3b.json`) | yes |
| F825 binomial detection | 64%, 62% | 64%, 62% (`results/t743/t743.md:27`) | yes |
| F857 needed, null SD, power | +.029, .0176, 88% | .029, .01757, 88.4% by the same normal approximation | yes |

`compare.txt`: 405 audit cells and 32 counts cells, 0 differing. The 111 fields of the README
counts and per-item tables agree with the replay, where a cut-off cell counts as agreeing.
`scripts/t1236_numbers.py` finds all 294 numbers in audit.csv's text columns somewhere in the
cited folder or ledger rows. Its only two printed lines are `20,` taken from `20/20,`. That is a
presence check, not a check of each number against its own line.

## Disagreements with the text

No rounding slip found.

1. The per-item table in `results/t803/README.md` cuts long cells off. One cut changes a number:
   line 100 (F872) reads `unplanted 0-1/2`; `results/t803/audit.csv:24` has `unplanted 0-1/20`,
   which `results/t781/plan.md` supports (0, 0, 0 and 1 of 20). Other cut cells, which lose text
   only: lines 78 (F711, two cells), 90 (F772), 92 (F777).
2. The script holds 26 hand-written records and stops on any other set of `refuted` rows from
   F705 on. Today's ledger has 88. The findings.csv committed with T803's results (b02a3d4a)
   already holds F900, so the script does not run on that file either. F905 does say it ran on
   the findings as of F894, and that reproduces.

## Departures

* The first f894 run failed on my wrapper; fixed and recorded as amendment 1 in the plan.
* Arm `b02a3d4a-f894` was added after seeing that `b02a3d4a` stopped (amendment 1).
* The f894 arm cuts a copy of findings.csv (`scripts/t1236_cut.py`). No old script was changed.

## Files

`scripts/t1236_run.sh`, `scripts/t1236_cut.py`, `scripts/t1236_compare.py`, `scripts/t1236_numbers.py`.
