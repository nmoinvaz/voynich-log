# T1207 · T658 replays byte for byte

**Supported.** T658's two scripts, run unchanged, give `controls.md` and `tables.md` byte-identical to
`results/t658/`. The screen's output equals the eligibility list in `results/t658/plan.md`. The call is
again Few, with 7 of 89 pairs.

59 published numbers were checked against the replay. 56 match. Three ratios in the prose are off by one in
the last digit. They are rounding slips in T658's write-up, not replay differences: the tables both runs wrote
are identical.

| # | Published at | Value | O/E | Correct rounding | Likely cause |
|---:|---|---:|---:|---:|---|
| 5 | results/t658/README.md:11 (y→o, IT2a) | 1.294 | 1.294533 | 1.295 | rounded twice, from 1.2945 |
| 8 | results/t658/README.md:12 (y→d, IT2a) | 1.286 | 1.286502 | 1.287 | rounded twice, from 1.2865 |
| 50 | findings.csv:741 (q→sh, ZL) | 1.64 | 1.634701 | 1.63 | rounded twice, from 1.635 |

None of the three enters the call, which rests on the tests and the controls. I read the rule's "decisive
number" that way.

## Note 1: F740's "25 of 28"

F740 says "25 of 28 being deficits displaced". The replay gives 25 shortages that share a row or column with
a planted excess, as `amendment.md` says. 24 of them meet the displacement rule, as `README.md` says.
The 25th is trial 19's sh→q, which still counts.

## Scope

The full run, no subset. No solver. Neither script computes a drift value. See [plan.md](plan.md).

## Commands

`bash scripts/t1207_run.sh` from the worktree root. It redirects output and records exit codes
([exit_codes.txt](replay/exit_codes.txt)). It patches nothing. The whole run took 11 s.

    PY="nice -n 10 uv run -q --no-project --python 3.14 --with numpy python -I -B"
    ARGS="~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl"

| Command | Exit | Expected | Output in replay/ |
|---|---:|---|---|
| `$PY scripts/t658_screen.py $ARGS` | 0 | 0 | screen.md |
| `$PY scripts/t658_pairs.py $ARGS --original` | 1 | 1, the registered control failed | controls.md |
| `$PY scripts/t658_pairs.py $ARGS` | 0 | 0 | tables.md |
| `$PY scripts/t658_screen.py $ARGS --mutate=self` | 1 | non-zero | mutate-self |
| `$PY scripts/t658_pairs.py $ARGS --mutate=bh` | 1 | non-zero | mutate-bh |
| `$PY scripts/t658_pairs.py $ARGS --mutate=reverse` | 1 | non-zero | mutate-reverse |
| `$PY scripts/t658_pairs.py $ARGS --mutate=target` | 1 | non-zero | mutate-target |
| `$PY scripts/t658_pairs.py $ARGS --mutate=cutoff` | 1 | non-zero | mutate-cutoff |
| `$PY scripts/t658_pairs.py $ARGS --mutate=tie` | 1 | non-zero | mutate-tie |
| `python3.14 -I -B scripts/t1207_compare.py` | 1 | 1 when a number differs | [compare.md](compare.md) |

Each mutation stopped on its own check, named in its `.err` file.

No replayed file exceeds 100 kB. Hashes are in [texts.sha256](replay/texts.sha256).

## Every compared number

| # | Published at | Quantity | T658 | Replay | Same |
|---:|---|---|---|---|---|
| 1 | results/t658/README.md:3 | eligible pairs | 89 | 89 | yes |
| 2 | results/t658/README.md:3 | replicated pairs | 7 | 7 | yes |
| 3 | results/t658/README.md:11 | O/E y→o ZL3b | 1.272 | 1.272 | yes |
| 4 | results/t658/README.md:11 | O/E y→o GC2a | 1.308 | 1.308 | yes |
| 5 | results/t658/README.md:11 | O/E y→o IT2a | 1.294 | 1.295 | NO |
| 6 | results/t658/README.md:12 | O/E y→d ZL3b | 1.280 | 1.280 | yes |
| 7 | results/t658/README.md:12 | O/E y→d GC2a | 1.248 | 1.248 | yes |
| 8 | results/t658/README.md:12 | O/E y→d IT2a | 1.286 | 1.287 | NO |
| 9 | results/t658/README.md:13 | O/E o→q ZL3b | 1.392 | 1.392 | yes |
| 10 | results/t658/README.md:13 | O/E o→q GC2a | 1.377 | 1.377 | yes |
| 11 | results/t658/README.md:13 | O/E o→q IT2a | 1.399 | 1.399 | yes |
| 12 | results/t658/README.md:14 | O/E d→q ZL3b | 1.361 | 1.361 | yes |
| 13 | results/t658/README.md:14 | O/E d→q GC2a | 1.314 | 1.314 | yes |
| 14 | results/t658/README.md:14 | O/E d→q IT2a | 1.362 | 1.362 | yes |
| 15 | results/t658/README.md:15 | O/E s→q ZL3b | 1.260 | 1.260 | yes |
| 16 | results/t658/README.md:15 | O/E s→q GC2a | 1.298 | 1.298 | yes |
| 17 | results/t658/README.md:15 | O/E s→q IT2a | 1.288 | 1.288 | yes |
| 18 | results/t658/README.md:16 | O/E q→ch ZL3b | 1.698 | 1.698 | yes |
| 19 | results/t658/README.md:16 | O/E q→ch GC2a | 1.603 | 1.603 | yes |
| 20 | results/t658/README.md:16 | O/E q→ch IT2a | 1.734 | 1.734 | yes |
| 21 | results/t658/README.md:17 | O/E q→sh ZL3b | 1.635 | 1.635 | yes |
| 22 | results/t658/README.md:17 | O/E q→sh GC2a | 1.542 | 1.542 | yes |
| 23 | results/t658/README.md:17 | O/E q→sh IT2a | 1.615 | 1.615 | yes |
| 24 | results/t658/README.md:5 | T586 pairs among the seven | 4 | 4 | yes |
| 25 | results/t658/README.md:5 | of the seven, pass in IT2a in excess | 7 | 7 | yes |
| 26 | results/t658/README.md:22 | of the seven, pairs with q | 5 | 5 | yes |
| 27 | results/t658/plan.md:32 | q above ch forward/reverse ZL3b | 63/23 | 63/23 | yes |
| 28 | results/t658/plan.md:32 | q above ch forward/reverse GC2a | 62/25 | 62/25 | yes |
| 29 | results/t658/README.md:32 | additional calls, original control | 28 | 28 | yes |
| 30 | results/t658/README.md:32 | additional calls that are shortages sharing a row or column | 25 | 25 | yes |
| 31 | results/t658/amendment.md:4 | the same count in amendment.md | 25 | 25 | yes |
| 32 | results/t658/README.md:46 | original additional calls per trial | 1.40 | 1.40 | yes |
| 33 | results/t658/README.md:47 | displaced calls | 24/28 | 24/28 | yes |
| 34 | results/t658/README.md:48 | remaining additional calls per trial | 0.20 | 0.20 | yes |
| 35 | results/t658/README.md:44 | trials recovering all three | 20/20 | 20/20 | yes |
| 36 | results/t658/README.md:45 | unplanted trials with no calls | 19/20 | 19/20 | yes |
| 37 | results/t658/README.md:39 | trial 19 sh→q shortage still counted | True | True | yes |
| 38 | results/t658/README.md:49 | single pairs at 16/20 or better | 51/89 | 51/89 | yes |
| 39 | results/t658/README.md:60 | pairs unable to reach their target | 14 | 14 | yes |
| 40 | results/t658/README.md:51 | same direction in ZL and GC before filter | 10 | 10 | yes |
| 41 | results/t658/README.md:52 | deficits removed by the filter | q→t, y→q, s→ch | q→t, y→q, s→ch | yes |
| 42 | results/t658/README.md:81 | original control exit code | 1 | 1 | yes |
| 43 | findings.csv:741 | F740 verdict: rule's call | Few. 7/89 | Few. 7/89 | yes |
| 44 | findings.csv:741 | F740 ratio y→o (ZL) | 1.27 | 1.27 | yes |
| 45 | findings.csv:741 | F740 ratio y→d (ZL) | 1.28 | 1.28 | yes |
| 46 | findings.csv:741 | F740 ratio o→q (ZL) | 1.39 | 1.39 | yes |
| 47 | findings.csv:741 | F740 ratio d→q (ZL) | 1.36 | 1.36 | yes |
| 48 | findings.csv:741 | F740 ratio s→q (ZL) | 1.26 | 1.26 | yes |
| 49 | findings.csv:741 | F740 ratio q→ch (ZL) | 1.70 | 1.70 | yes |
| 50 | findings.csv:741 | F740 ratio q→sh (ZL) | 1.64 | 1.63 | NO |
| 51 | findings.csv:741 | F740 ratio range GC2a | 1.25-1.60 | 1.25-1.60 | yes |
| 52 | findings.csv:741 | F740 ratio range IT2a | 1.29-1.73 | 1.29-1.73 | yes |
| 53 | findings.csv:741 | F740 pairs passing before the amendment | 10 pairs | 10 pairs | yes |
| 54 | findings.csv:741 | F740 triple plants found | 20/20 | 20/20 | yes |
| 55 | findings.csv:741 | F740 unplanted shuffles with no call | 19/20 | 19/20 | yes |
| 56 | findings.csv:741 | F740 extra calls per trial, registered | 1.40 | 1.40 | yes |
| 57 | findings.csv:741 | F740 25 of 28 (see note 1) | 25 of 28 | 25 of 28 | yes |
| 58 | findings.csv:741 | F740 extra calls per trial, amended | 0.20 | 0.20 | yes |
| 59 | findings.csv:741 | F740 pairs detected 16/20 at 1.70 | 51 of 89 | 51 of 89 | yes |

