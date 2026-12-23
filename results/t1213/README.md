# T1213: replay of T736

**supported.** Every number T736's scripts produce reproduces exactly. One range written by hand in `results/t736/notes.md` differs from T736's own table (text slip 1); it decides nothing.

Full replay, no subset, one process at nice -n 10, Python 3.14 with numpy, `PYTHONHASHSEED=0`, research checkout 816e49d8, ledger 2f67a348. No solver and no drift statistic.

## Commands

`scripts/t1213_t736_run.sh` is `scripts/t736_run.sh` with S and OUT pointed at this worktree. `scripts/t736_groups.py` is unchanged.

| Command | Exit |
|---|---:|
| `t1213_t736_run.sh fixture` | 0 |
| `t1213_t736_run.sh inventory` | 0 |
| `t1213_t736_run.sh gate ZL3b` | 0 |
| `t1213_t736_run.sh gate IT2a` | 0 |
| `t1213_t736_run.sh score ZL3b` | 0 |
| `t1213_t736_run.sh score IT2a` | 0 |
| copy `notes.md`, then `t1213_t736_run.sh report` | 0 |
| `t1213_t736_run.sh fixture --mutate=groups` (must fail) | 1, grouping fixture differs |
| `t1213_t736_run.sh fixture --mutate=cut` (must fail) | 1, gate threshold fixture differs |

`score ZL3b` also passed the script's check that all 452 pairs equal T721's (49, E 31.4).

## Files

Byte-identical: `fixture.log`, `inventory.md`, `inventory.log`, `gate_ZL3b.json`, `gate_ZL3b.log`, `gate_IT2a.json`, `gate_IT2a.log`, `score_ZL3b.json`, `score_ZL3b.log`, `score_IT2a.json`, `score_IT2a.log`, `t736.md`, `report.log`. `notes.md` is a copy, not a replay.

Not identical:

| File | Difference |
|---|---|
| `done.gate_ZL3b.txt`, `done.gate_IT2a.txt` | clock time only |
| `done.score_ZL3b.txt`, `done.score_IT2a.txt` | clock time; the original also lists a first run that exited 1 before the run that exited 0. Its log was overwritten, so the cause is not known. The replay passed on the first run |

New in the replay: `done.fixture.txt`, `done.inventory.txt` and `done.report.txt` (T736 committed the first two at 3ea834d6, with times only, and they are not in its final folder), and the two planted-fault logs, with the home path written as `~`.

`scripts/t736_groups.py` changed between the gate commit (3ea834d6) and the results commit (847a4616): `score` stopped computing p and an interval for groups that fail the gate. The gate code did not change, and the replay with the final script reproduces the gate files byte for byte. The likely reason for the first `score` exit 1 is section C, with expectation 0; this was not tested.

## Compared numbers (findings row F824)

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Verdict, hands and sections, both readings | untestable | untestable | yes |
| Gate passers in each family | hand 2, herbal | hand 2, section H | yes |
| ZL hand 2 O/E, p | 1.47, .011 | 1.466, .0113 | yes |
| ZL herbal O/E, p | 1.57, .0001 | 1.567, .0001 | yes |
| ZL Currier B O/E, p | 1.52, .002 | 1.52, .0017 | yes |
| IT2a hand 2, herbal, Currier B O/E | 1.50, 1.50, 1.51 | 1.499, 1.504, 1.506 | yes |
| Lowest defined group O/E (ZL, IT2a) | none below 1 | 1.17, 1.17 | yes |
| Herbal pairs of 452, pages | 394, 78 | 394, 78 | yes |
| Hand 2 pairs, pages | 103, 14 | 103, 14 | yes |
| Hand 1 and Currier A pairs | 314 | 314 | yes |
| Hand 1 observed, E, O/E (ZL) | 20, 12.3, 1.62 | 20, 12.33, 1.62 | yes |
| Hand 1 O/E (IT2a) | 1.43 | 1.43 | yes |
| Small groups O/E range, pairs of the seven | 1.17-1.85, 1-8 | 1.17-1.85, 1-8 | yes |
| Hand 1 planted total, cut | 17, 18 | 17, 18 | yes |

Section C (1 pair, expectation 0) has no O/E and is outside the range.

## Hand-written text against the replayed tables

The counts in `plan.md` and `notes.md` match `inventory.md`, the gate files and the score files, except the first item below.

1. **Text slip.** `results/t736/notes.md:8` gives hand 1's same-glyph O/E range in ZL3b as ".27 to .66". T736's own table, `results/t736/t736.md:90`, has class C for hand 1 at 15/22.1 = **0.68**, so the range is .27 to .68.
2. Wording, not a number: `notes.md:6` says "the same 314 pages' pairs". These are 314 pairs on 66 pages (`inventory.md`).
