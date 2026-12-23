# T1385 plan: recount of T189 (#988)

Fixed before any count. Sources read so far: issue #988, the T189 section of `results/t184_192.md`, the T189 task row and F191.

## Run

- surface-laptop-4, Python 3.10.0 standard library, one process, below-normal priority.
- Data: `../../voynich-log/dl/ivtff/ZL3b-n.txt` and `../../voynich-log/dl/bible/Latin.xml`.
- Solver commit on origin/main: 73d38a1c (not used).

## Prior knowledge

A handover note from my earlier T1368 recount records loader conventions of `t184_192.py`: P loci only, a-z words, tags removed with no gap, `[a:b]` first. So the first pass is not blind to those. I have no note on how T189 pairs paragraphs, draws pairs or cuts the Latin control.

## Conflict in the sources

The report's column says "mean of 200 draws". The task row and the issue say 500 pairs drawn 50 times. p .005 is 1/201, and 50 draws cannot give less than 1/51 = .0196. The report row is judged, so the target is 200 draws. The 50-draw result is shown beside it.

## First pass (before reading the reviewed code)

- Voynich: P loci, a paragraph from `<%>` to `<$>`, page language from `$L`. `.`, `,`, `<->` and `<~>` split words. `[a:b]` reads a, `{..}` keeps its letters, only a-z words count.
- Pairs: paragraphs adjacent on one page, both of 20 words or more.
- Random pool: all such paragraphs of the same language; a pair must come from two pages. Each draw is the mean JS (base 2) of 500 pairs taken with replacement.
- Latin: lowercase letter runs of the verses in file order, 1,500 paragraphs of 40 words, 5 to a page. That is a guess chosen to give the reported 1,200 pairs.
- p = (1 + draws with mean <= consecutive mean) / (1 + draws).
- Also computed, not deciding: the exact mean over all cross-page pairs, and a Chernoff bound on the chance that a draw reaches the consecutive mean.

Later conventions taken from the reviewed code are listed in the README as fitted.

## Deciding rows

| Row | Target (A, B, Latin) | Bar |
|---|---|---|
| consecutive pairs | 119, 350, 1200 | equal |
| JS consecutive | .822, .837, .774 | equal at 3 decimals |
| JS random | .870, .889, .866 | within 4 sqrt(SEt^2+SEo^2) + .0005 |
| p | .005 each | within 4 SE + .0005, pooled SE at the floor |
| call | continuity, control passes | A, B and Latin lower than random with p < .01 |

- SEo = sd of my draw means / sqrt(my draws). SEt = SEo sqrt(my draws / 200).
- At the floor: pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2), SE = sqrt(pbar(1-pbar)/n) for each run.
- F191 repeats these values and is checked against the same rows.
- Loader: the committed one judges. The logged-era brace delete judges only if the values reproduce under it alone; both are reported.

## Outputs

`scripts/t1385_recount.py`, `scripts/t1385_compare.py` (with a negative control), `results/t1385/{first_pass/, recount.json, checks.csv, unstated.csv, README.md}`. Two runs must be byte-identical.
