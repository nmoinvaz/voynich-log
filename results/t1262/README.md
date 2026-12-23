# T1262: recount of T721

## Verdict: refuted, on one bootstrap value

Every exact value matches. One draw-based value is outside the tolerance written before the counts:

| Value | T721 | Recount | Allowed distance | Distance |
|---|---|---|---|---|
| ZL3b post-stem O/E interval, lower end | 1.30 | 1.269 | 0.022 | 0.031 |

It is printed at `results/t721/t721.md:3`, `results/t721/t721.md:16`, `results/t721/notes.md:3` and `findings.csv:812`.

What the failure is and is not:

- It is not a counting or parsing error. NumPy's `default_rng(721)` on the recount's own page totals gives 1.2972483346821888, the value in `score_ZL3b.json`.
- It is a high draw at seed 721. Over 200 NumPy seeds the lower end had mean 1.270, sd 0.0086, range 1.246 to 1.294. With 200,000 draws it is 1.271.
- The tolerance used an sd from 20 replicates (0.0055), which was low. `se.txt` has 200 standard library replicates, run afterwards: mean 1.2694, sd 0.0087. With that sd the printed 1.30 is inside by 0.0006, and T721's unrounded 1.2972 is still outside (3.2 sd). The pre-written tolerance decides here.
- No conclusion of T721 depends on it. ZL3b: 49 against 31.36, p at 0.0001, and the interval 1.27 to 1.87 still contains the openers' 1.79. The run-start verdict holds in both readings.

The two NumPy figures above come from a throwaway diagnostic that is not committed. The recount itself uses the standard library only.

## What ran

Each command from the worktree root, under `nice -n 10`, Python 3.14.

| Command | Exit | Note |
|---|---|---|
| `python3 -B scripts/t1262_recount.py --conv own results/t1262/own.json` | 0 | natural reading, committed before any reviewed code was read; two runs byte-identical |
| `python3 -B scripts/t1262_recount.py results/t1262/recount.json` | 0 | reviewed convention; two runs byte-identical |
| `python3 -B scripts/t1262_unstated.py > results/t1262/unstated.csv` | 0 | two runs byte-identical |
| `python3 -B scripts/t1262_checks.py` | 0 | 439 checks, 4 failed (the one value, four places); two runs byte-identical |
| `python3 -B scripts/t1262_se.py > results/t1262/se.txt` | 0 | diagnostic; two runs byte-identical |

`own.json` was made at commit e3e866e8, when the natural reading was the script's only behavior. The current script rebuilds it byte for byte with `--conv own`, exit 0.

## Correction to the plan

`plan.md` was written before the issue body had been displayed, though it says the issue had been read. Its decision rule is not the issue's. The verdict here follows the issue's rule. A correction is appended to the plan.

## Unstated steps

`unstated.csv` gives each step's effect in both directions. The natural reading gave 457 pairs on 88 pages (ZL3b) and 469 on 91 (IT2a), against T721's 452 and 465. The reviewed convention gives T721's counts exactly.

| Step | Reviewed convention | Effect |
|---|---|---|
| Pages | only pages with a Currier language | changes pair counts |
| Words with `?`, apostrophe or `@nnn;` | dropped, so the next word stands in | changes pair counts and E |
| `<~>` | removed, joining the two words | no effect on the figures tabled |
| Benched gallows | counted as their gallows | no effect on the figures tabled |
| Paragraph start | `<%>` or an `@` locus | 1 opener pair at most |
| P line with no kept word | removed, neighbors pair | no effect |
| Page names | `f<n>r/v` only | no effect |
| First split | first gap with any word before and after | up to 3 post-stem pairs |
| Stem, seven pairs, plant | as the natural reading | none |

## Text slips and limits in T721's files

1. `results/t721/plan.md:11` and `scripts/t721_post.py:4` say the ZL `<->` gap. The IT2a run uses IT2a's own `<->` marks.
2. `results/t721/notes.md:5` and `findings.csv:812` say the post-stem interval contains, or does not lie below, the openers' O/E. That holds for ZL3b only. The IT2a interval (`results/t721/t721.md:49`, 1.23 to 1.75) lies wholly below its openers' 1.79. T721's verdict rule is unaffected, since p < .05 decides first.

## Not checked

- `findings.csv:812` says a rerun gave identical scores. T721's scripts were not run.
- `results/t721/notes.md:6` gives the fixed-line exchange as the reason the openers read 1.79 here against T658's 1.37. Both numbers check, but the reason was not tested. The two also differ in pages and line pairs.
