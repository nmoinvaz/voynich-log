# T1526: recount of T496 (hands inside Currier B)

**Verdict: refuted, on one worded statement only.** Every number in F585 reproduces, both control
outcomes follow, and the call control-failed stands.

## The failing case

F585's caveat says "only the herbal section holds two B hands" (`findings.csv:586`). T496's plan
says the same (`results/t496/plan.md:16`). The text section also holds two: hand 2 on four
Currier B pages and hand 5 on one, f66r. The plan's own table shows it (`results/t496/plan.md:12`).

What holds is narrower: only the herbal section has two hands with enough pages to compare. One
page gives no spread for a Welch t and no within-group pair for the bigram test. The plan of this
recount listed the caveat's wording as a deciding row before any count, so the row is judged as
written.

## Numbers

Judged under T496's choices for the steps its plan leaves open (`recount_reviewed.json`).

| Planted o to a | T496 | Recount | First counts, own choices |
|---:|---:|---:|---:|
| 0% | 0 | 0 | 0 |
| 1% | 0 | 0 | 0 |
| 2% | 0 | 0 | 0 |
| 5% | 0 | 0 | 1 |
| 10% | 0 | 0 | 3 |
| 20% | 13 | 15 | 16 |

Detected means min p < .005, of 20 draws.

| Value | T496 | Recount |
|---|---:|---:|
| Herbal B pages | 32 | 32 |
| Hand 2 pages | 20 | 20 |
| Hands 3 and 5 pages | 12 | 12 |
| sd of per-page o rate | .022 | .022 |
| sd of per-page a rate | .029 | .029 |

- The positive control fails: 0 of 20 at 5%, against a bar of 16. The first counts give 1 of 20.
- The negative control passes: 0 of 20 at p < .005 and 1 of 20 at p < .05.
- The 240 single-draw p values all lie within 2.9 Monte Carlo SE of `control.json`.
- At 20% the recount reads 15 against 13. Draws 0 and 10 have p near .005. With 2,000,000
  relabelings (`tail.json`) draw 0 is .0047 and draw 10 is .0054, so Monte Carlo noise decides
  such draws.
- The 20% row has a wide limit (12.0 draws), as the plan warned.

## Unstated steps

`unstated.csv` lists them. None changes the control outcomes or the call.

One is a design point. T496 scores each planted draw against a null built from the unplanted
pages (`scripts/t496_hands_in_B.py:85`), which is not a permutation null of the planted data.
Rebuilding the null on the planted pages leaves every detection count unchanged.

## Text slips

1. `results/t496/plan.md:16` and `findings.csv:586`: the two-hands statement above.
2. The T1526 row and issue say "detected at p < .01". The counts 0, 0, 0, 0, 0, 13 are at
   min p < .005. At p < .01, T496's frequency test reads 17 at 20% and its bigram test 4.
3. T496's task row (`tasks.csv:497`) sets the bar at p < .01. Its plan and code use .005. The
   gate fails under both.
4. No script in the repository writes `results/t496/page_sd.log`. Its numbers reproduce.

## Independence

Before the counts were committed (3f18293a), this recount read `results/t496/plan.md`,
`results/t496/control.json`, `results/t465/plan.md`, the start of `results/t465/t465.json`, and
the F585, T465, T496 and T1526 rows. It read no T496 or T465 script and no T496 log.

Earlier tasks of this runner had read `vx.py` and `zl_lines`, both of which T496 imports. Notes
from those tasks on how `vx.lines` reads braces and odd words were known when the plan was written.

## Commands

Run from the worktree root on a Mac mini with Python 3.14.10, standard library only, at
`nice -n 10`. `I` is `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`.

| Command (`python3.14 -I -B scripts/...`) | Output in `results/t1526/` | Exit |
|---|---|---:|
| `t1526_recount.py $I` | `recount.json` | 0 |
| `t1526_recount.py $I --braces delete` | `recount_nobraces.json` | 0 |
| `t1526_recount.py $I --glyphs letters` | `recount_letters.json` | 0 |
| `t1526_recount.py $I --reviewed` | `recount_reviewed.json` | 0 |
| `t1526_recount.py $I --reviewed null seeds` | `reviewed_but_tilde.json` | 0 |
| `t1526_recount.py $I --reviewed tilde seeds` | `reviewed_but_null.json` | 0 |
| `t1526_recount.py $I --reviewed tilde null` | `reviewed_but_seeds.json` | 0 |
| `t1526_tail.py $I` | `tail.json` | 0 |
| `t1526_checks.py` | `checks.csv` | 0 |

A second run of `recount.json`, `recount_reviewed.json` and `tail.json` was byte-identical under
`cmp`, as was a second `checks.csv`.
