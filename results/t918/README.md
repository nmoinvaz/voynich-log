# T918: do Voynich words keep their own clumping habit from page to page?

Issue #521, plan `plan.md` (hash in `plan.sha256`), script `scripts/t918_run.py`.

## Verdict: refuted

In Currier B, how much a word clumps on one half of the pages says almost nothing about how much it clumps
on the other, once frequency, length and spelling are held.

| reading | types | r | p | refuted at or below |
|---|---|---|---|---|
| ZL3b | 412 | .066 | .115 | .08 |
| IT2a | 424 | .013 | .420 | .08 |

The gate passed every row (`gate.csv`, 200 copies each). Ranges are ZL3b / IT2a.

| plant | mean r | supported | refuted |
|---|---|---|---|
| shuffled | .005 / .003 | 0 / 1 | 179 / 184 |
| 30% of types given their own pages | .236 / .222 | 184 / 173 | 1 / 1 |
| page style, four variants | .016 to .047 | 0 to 6 | 146 to 182 |

A habit as strong as the planted one would almost never have scored as refuted. IT2a clears the planted
clumping bar by only 3 copies (173 against 170).

## Beside, no verdict

| text | r ZL3b | r IT2a |
|---|---|---|
| Currier A (p .13 / .18) | .083 | .071 |
| B, halves by alternate quires | .113 | .050 |
| 38 Bible stretches, mean (lowest) | .416 (.264) | .413 (.274) |
| 20 Timm texts, mean (lowest) | .221 (.114) | .220 (.125) |
| 9 Naibbe stretches, mean (highest) | -.002 (.081) | -.001 (.063) |

Halves by quire put ZL3b at .11, above the .08 line. The controls were not split by quire.

The most and least clumped types are in `types.csv`.

## With spelling left in (added after scoring, no verdict)

The regression removes spelling, which could also remove a real habit that goes with spelling.
`scripts/t918_posthoc.py` reruns r holding only the counts (`posthoc.csv`). Values are ZL3b / IT2a.

| text | mean r | lowest | highest |
|---|---|---|---|
| Voynich B | .131 / .086 | | |
| 200 shuffles | .001 / -.002 | -.146 / -.136 | .181 / .148 |
| Bible stretches | .453 / .455 | .324 / .308 | .589 / .590 |
| Timm texts | .378 / .383 | .277 / .275 | .549 / .463 |
| Naibbe | -.008 / -.008 | -.085 / -.072 | .075 / .069 |

Shuffles reach the Voynich value in .5% of draws in ZL3b and 4.5% in IT2a. So a small repeating part is
likely, and it goes with spelling. It stays far below the lowest Bible stretch and the lowest Timm text.

## Reading

- Counts against word-for-word plaintext, where a word keeps its topic habit.
- Counts against the Timm texts as a match for how B spreads its words over pages.
- A Naibbe-style letter cipher gives the same near zero. This does not show that B is one.

## Note on the pilot

The page-style figures in the issue (supported 3 and 1) came from a plant that favored only the families the
regression does not name. Its second dealing replaced the first. The gate runs named and unnamed families
separately. `scripts/t918_pilot.py` reproduces the issue's figures.

## Data and rerun

- fRos has P loci in ZL3b only (37 tokens), so B is 83 pages in ZL3b and 82 in IT2a (`reader.csv`).
- Rerun with `python -I` gave byte-identical CSV files and verdict.
