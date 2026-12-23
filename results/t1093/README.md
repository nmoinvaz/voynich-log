# T1093 · Does T646 reproduce on a replay of its own scripts? (#696)

**supported**: every decisive number in the replayed scope reproduces. 58 replayed files are byte-identical to
T646's stored ones. One cell of a planted control differs, which T646 and the plan record as following Python's hash
seed.

Scope: the whole GC2a arm (38 jobs, every scored row), the ZL jobs behind the ZL values F790 quotes (t219, t225, t327,
t358, t369, t375, t383a, t434b, t630), the exploratory script and the scorer. Plan: [plan.md](plan.md). The other 29 ZL
jobs were not replayed.

## Compared numbers

Logged is F790 and `results/t646/`. A / B where there are two.

| Number | Logged | Replayed | Match |
|---|---|---|---|
| testable rows that replicate, GC2a | 38 of 42 (90%) | 38 of 42 (90%) | yes |
| weaker rows | 1b, 1f, 9b | 1b, 1f, 9b | yes |
| contradicting by the scorer | 7b | 7b | yes |
| not testable | 4a, 11a | 4a, 11a | yes |
| by finding | 32 of 36 | 32 of 36 | yes |
| by numbered item | 9 of 12 | 9 of 12 | yes |
| 2a junction z, GC2a | 40.0 / 123.9 | 40.0 / 123.9 | yes |
| 2a junction z, ZL | 33.3 / 102.2 | `t327.out` identical | yes |
| 6a echo, GC2a | +.054, z 6.9 | +.054, z 6.9 | yes |
| 6a echo, ZL | +.053, z 7.1 | +.053, z 7.1 | yes |
| 8a line-final `m`, GC2a | +.138, z 33.8 | +.138, z 33.8 | yes |
| 8a line-final `m`, ZL | +.142, z 36.2 | +.142, z 36.2 | yes |
| 9a plume to next word, z, GC2a / ZL | 6.90 / 7.36 | 6.90 / 7.36 | yes |
| 11b last word F, GC2a / ZL | +.217 / +.218 | +.217 / +.218 | yes |
| 7b ending link R in A, GC2a / ZL | .078 / .049 | .078 / .049 | yes |
| 7b jackknife SE, GC2a A | .016 | .016 | yes |
| A link, lines with another word count (1,867) | .099 | .099 | yes |
| A link, lines with the same count (2,252) | .048 | .048 | yes |
| T419b no-class plant Q3, GC2a A (`gc/t419b.md:24`) | .38 | .40 | no, not decisive |

## Files

| Compared with `results/t646/` | Identical | Differ |
|---|---:|---:|
| `zl/` job outputs | 11 | 0 |
| `gc/` job outputs | 39 | 1 (`t419b.md`) |
| `t630_controls.md` of both arms (replayed as `controls.md`) | 2 | 0 |
| `scores.md`, `scores.json`, `table.md`, `exploratory.md` | 4 | 0 |
| scorer on the stored folders: `scores.md`, `scores.json` | 2 | 0 |
| `controls.md` | 0 | 1 |

- `controls.md` differs only because 29 ZL jobs were left out (they read "not run") and because T646 added prose by
  hand. The 9 replayed ZL jobs all read "yes".
- Other files under `replay/` are job stdout, logs and T630 side files that T646 did not commit.
- [diffs.txt](replay/diffs.txt) holds the two differences. [texts.sha256](replay/texts.sha256) lists every output.
  `zl/t383a.json`, `gc/t383a.json` and `gc/t327c.out` are over 100 kB, so only their hashes are committed. All three have
  stored copies and are identical to them.

## Commands

From the worktree root, Python 3.14.7, numpy 2.5.5, one process, nice -n 10, archive at 816e49d8.

| Command | Exit |
|---|---|
| `gtimeout 4h sh scripts/t1093_run.sh` | 144: killed as GC job `item3` started |
| `gtimeout 2h sh scripts/t1093_resume.sh` | 0 |
| `uv run --no-project python -I -B scripts/t1093_compare.py .` | 0 |

All 47 jobs exit 0 (9 ZL, 38 GC). The check, both scorer runs and the exploratory script exit 0
([steps.log](replay/steps.log)).

- The first run was stopped from outside after 1 h 40 min, well under its cap. The cause is not known. The resume script
  runs only what was left: GC `item3`, `t326`, `t194`, `t611`, `t630` and the later steps.
- Wall time was 1 h 46 min, against about 1 hour expected. The Mac's load reached 210.
- No old script was changed or copied. `scripts/t1093_*` are wrappers only.

## A note on the text

The replay reproduces the numbers, not the reading of the rule. `results/t646/README.md` and `table.md` give the call as
"in doubt" because 7b contradicts. F790 is logged "supported" and says none contradicts by the issue's rule. F790 records
this difference itself.
