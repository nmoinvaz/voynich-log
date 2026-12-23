# T1246 · T851 reproduces exactly

[Issue 849](https://github.com/nmoinvaz/voynich-log/issues/849) · [Plan](plan.md) ·
[All 73 compared values](compare.md) · [Replayed files](replay/) · [Hashes](replay/texts.sha256)

**Supported.** All six T851 CSVs regenerate byte for byte. Every number in the T851 README and
in F938 matches, and every mode exited as planned. The full replay ran, with no subset.

T851's own outcome stands as logged: untestable, because only one marked token can change pages.

![Marks by stratum kind, T851 against the replay](marks.svg)

## Compared values

| Value | T851 | Replay |
|---|---|---|
| Single-page strata, tokens, marks | 8,632 · 9,160 · 230 | same |
| Constant multipage strata, tokens, marks | 3,049 · 25,551 · 40 | same |
| Mixed strata, tokens, marks | 1 · 26 · 1 | same |
| Total strata, tokens, marks | 11,682 · 34,737 · 271 | same |
| Marks that can change pages | 1 | same |
| Uniform arm calls | 0/100 | same |
| Favored-page arm calls | 0/100 | same |
| Trials with zero pairs, zero null mean, p = 1 | 200 of 200 | same |
| Gate status | untestable | same |
| Page weight, null draws (script constants) | 8 · 999 | same |
| Plant call floor, negative call ceiling (script constants) | 80 · 10 | same |
| T167 hand 1: tokens, rate | 10,447 · 1.29% | same |
| T167 hand 2 | 10,773 · 0.55% | same |
| T167 hand 3 | 11,685 · 0.56% | same |
| T167 hand 4 | 502 · 1.20% | same |
| T167 hand 5 | 871 · 0.57% | same |
| T167 hand ? | 459 · 0.22% | same |
| T167 section B | 6,226 · 0.42% | same |
| T167 section C | 651 · 1.23% | same |
| T167 section H | 11,430 · 1.15% | same |
| T167 section P | 2,302 · 1.52% | same |
| T167 section S | 11,567 · 0.54% | same |
| T167 section T | 2,282 · 0.35% | same |
| `ZL3b-n.txt` SHA-256 in `gate.csv` | bf5b6d4a… | same |
| `coverage.csv` SHA-256 | ff14164b… | same |
| `gate.csv` SHA-256 | 14635963… | same |
| `reproduction.csv` SHA-256 | 599d8d12… | same |
| `strata.csv` SHA-256 | 28b78ec2… | same |
| `toy.csv` SHA-256 | 9777c7b1… | same |
| `trials.csv` SHA-256 | ba0bfef2… | same |

No drift rho or p is involved.

## Commands

Run from the worktree root at 58468603, with Python 3.14.10 and NumPy 2.5.5.

| Command | Exit |
|---|---:|
| `sh scripts/t1246_run.sh SCRATCH` | 0 |
| `python3.14 -I -B scripts/t1246_compare.py` | 0 |
| `python3.14 -I -B -c 'import sys,runpy; sys.path.insert(0,"scripts"); runpy.run_path("scripts/t1246_graph.py")'` | 0 |

Inside the wrapper, per [the plan](plan.md):

| Mode | Script and option | Exit | Ends with |
|---|---|---:|---|
| gate | `t851_gate.py` | 1 | `ValueError: untestable`, the registered stop |
| check | `t851_check.py` | 0 | 34,737 tokens checked |
| verify_gate | `t851_gate.py --verify`, against committed CSVs | 1 | `ValueError: untestable` |
| verify_check | `t851_check.py`, against committed CSVs | 0 | 34,737 tokens checked |
| mutate | `t851_gate.py --mutate=margin` | 1 | `ValueError: fixture margin or pairs`, the deliberate failure |

## Added scripts

No old script was changed or patched.

| Script | Purpose |
|---|---|
| `scripts/t1246_time.py` | Times the load step and one trial for the plan |
| `scripts/t1246_run.sh` | Copies the tree to scratch and runs the five modes |
| `scripts/t1246_compare.py` | Compares files and numbers, writes `compare.md` |
| `scripts/t1246_graph.py` | Draws `marks.svg` |
