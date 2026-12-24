# T1719 · Recount of T643 (q above ch inside a paragraph)

**Verdict: supported**, under the reviewed code's loader conventions. A blind
recount with my own loader choices missed 21 deciding rows. All of them trace
to unstated loader steps, which are a plan defect in T643 and not a failing check.

Under the reviewed conventions all 58 deciding rows match (ZL3b and IT2a):
mobility, F and R by section and pooled, exact expectations, exact tails
to the printed digits, goal, maximum, target, exact power, control counts
(within the draw tolerance) and gates, and the call "Ordered".

| Value | ZL3b T643 | ZL3b mine | IT2a T643 | IT2a mine |
|---|---|---|---|---|
| F / R pooled | 63 / 23 | 63 / 23 | 62 / 23 | 62 / 23 |
| Section A F / R | 32 / 13 | 32 / 13 | 31 / 13 | 31 / 13 |
| Section B F / R | 31 / 10 | 31 / 10 | 31 / 10 | 31 / 10 |
| Expected F / R | 37.106 / 24.673 | 37.106 / 24.673 | 35.753 / 24.386 | 35.753 / 24.386 |
| p(F) | 6.8256743e-12 | 6.8256743e-12 | 8.735259e-13 | 8.7352590e-13 |
| p(D) | 1.6161084e-07 | 1.6161084e-07 | 9.0894717e-08 | 9.0894717e-08 |
| Movable / variable paragraphs | 353 / 66 | 353 / 66 | 352 / 63 | 352 / 63 |
| Goal / maximum / target | 74 / 81 / 74 | 74 / 81 / 74 | 72 / 77 / 72 | 72 / 77 / 72 |
| Ordered / neighbors / unplanted (of 20) | 20 / 1 / 0 | 20 / 0 / 0 | 20 / 0 / 0 | 20 / 0 / 0 |
| Exact power | 100.0000% | 100.0000% | 100.0000% | 100.0000% |

Control counts are draw-based (my Random(1719), 20 trials, same count as T643's
20). Tolerance by the plan: ordered 4.36, neighbors 5.89 (ZL) and 4.36 (IT2a),
unplanted 4.36. A 400-trial supplementary run gives ordered 400 and 400,
neighbors 5 and 3, unplanted 2 and 2 (gates pass). The `Neighbors` ZL value 1
versus my 0 is within tolerance and the draws differ.

The positive control ran before the manuscript was scored (`controls_*.md`):
the dynamic program equals brute-force enumeration on seven toy pages, and the
conditional sampler hit its requested count on 400 of 400 draws. Plants reached
their targets in every trial. Calls: both p < .01 for both readings (Ordered).

## Stages

1. **Blind** (`blind.csv`, `tables_blind.md`, `controls_blind.md`; saved before any reviewed script was opened): 21 of 46 deciding rows fail, all in ZL
   except IT2a's expectations, tails and control goal/maximum/target (F and R observed matched in IT2a).
   Paragraph and line counts (calibration rows) were fitted before the plan.
2. **Reviewed conventions** (`checks_rev_keep.csv`, `tables_rev_keep.md`, `controls_rev_keep.md`): 0 failures in 58 deciding rows and 12 calibration rows.

`checks.csv` merges both stages; every failing row carries the line of
T643's value (`results/t643/tables.md:N` or `README.md:N`). Failing cases
are all blind-stage: file:line list in `checks.csv`, e.g.
`results/t643/tables.md:27` (ZL pooled F 63 vs blind 61).

## Unstated steps (T643 plan, T639 plan, rows) and what they do

| Step | Blind choice | Reviewed code's choice | Effect |
|---|---|---|---|
| Word used for the opening | first nonempty word, `?` or `@NNN;` words included (class other) | first fully alphabetic word (`[a-z]+`); lines with none are dropped | IT2a: expectations 35.544 vs 35.753; ZL also |
| Letters inside `{...}` | deleted | kept (committed loader) | ZL only. Deleted: F 61, R 23, E[F] 36.356, p(F) 3.25e-11. Kept: 63, 23, 37.106, 6.83e-12 |
| `[a:b]` | first alternative | first alternative, applied before tag removal | none |
| `<->` | tag removed | replaced by a word break | none for openings |
| Commas | word break | word break | none |
| Paragraph start | `<%>` or `@` marker, lines common to both files | `<%>` or `@` marker, or a page change; pages `f\d+[rv]\d?` with `$L` A or B | same counts |
| Glyph units | `ch` only at word start | glyph `ch` (`cth ckh cph cfh sh` are other) | none |
| Section for IT2a | page `$L` | page `$L` of the same file | none |

T643's logged values reproduce with letters inside `{...}` **kept**
(the committed loader). Deleting them, the loader convention named in the
task notes for runs before T796, does not reproduce them in ZL
(`tables_rev_delete.md`: F 61, D 38). IT2a has no braces and is unchanged.
I cannot tell from this single-commit worktree which loader ran at logging;
the values match the one that keeps the letters.

Sensitivity of the call: Ordered in every variant
(p(F) between 1.9e-13 and 3.3e-11, p(D) between 7.5e-8 and 5.8e-7); only
the printed digits depend on the loader.

## Commands and exit codes

All from the worktree root, `nice -n 10`, Python standard library only, data `dl`:

```sh
python3 -B scripts/t1719_recount.py dl results/t1719 --conv blind            # exit 0 (21 deciding rows fail)
python3 -B scripts/t1719_recount.py dl results/t1719 --conv rev_keep         # exit 0 (0 fail)
python3 -B scripts/t1719_recount.py dl results/t1719 --conv rev_delete       # exit 0 (12 fail)
python3 -B scripts/t1719_recount.py dl results/t1719 --conv rev_keep_noskip  # exit 0 (20 fail)
python3 -I -B scripts/t1719_checks.py results/t1719                          # exit 0
```

The script exits 2 if its own controls fail; none did.
`--conv rev_keep` was run under PYTHONHASHSEED 0 to 4: outputs byte-identical
to each other and to the committed results. The blind outputs regenerated
byte-identical to the copies saved before the reviewed scripts were read.
Runtime about 25 s per convention.

## Scope

Supports only that T643's numbers follow from its loader and rule. T643's own
caveats stand: an ordering effect under this shuffle, not a response to the
preceding line, no word meaning. No decoding was attempted. Nothing was committed or pushed.
