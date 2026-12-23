# T1413 plan: recount of T051 (#1016)

Fixed before any count. Sources read so far: issue #1016, `results/t051.md`, the T051 task row, F046, and the T044 task row (T051's row says "spectral distance" and lists T044 as its dependency; T044's row gives "top-100-word similarity networks"). No script of T051 or its imports has been opened.

## Run

- surface-laptop-4, Python 3.10.0 standard library, one process, below-normal priority.
- Data: `../../voynich-log/dl/ivtff/ZL3b-n.txt`.
- Solver commit on origin/main: 73d38a1c (not used).

## What the sources leave unstated

- The word reader (filter, braces, `[a:b]`, `@NNN;`, gaps).
- How T051 assigns pages to a section. The report says "Herbal A (4,094)"; F046 says "section bounds by folio number". Two readings are tried: by `$I`/`$L` page tags and by folio range.
- How a 2,500-word sample is taken from a section (first words, a random draw, chunks).
- What "spectral distance of top-100-word similarity networks" is exactly (similarity measure, window, how top-100 is chosen, which spectrum, which norm).

First pass: the five section word counts are independent of the spectral definition, so they are checked first and alone. The distance step has no stated definition. I will try the readings I can name in advance (below), report each, and only then read the reviewed code. Whatever I take from the code is listed in the README as fitted, not as independent confirmation.

Distance readings tried blind, in this order, each one run in full and reported:

1. D1: adjacent-word co-occurrence counts among the pooled top-100 words, row-normalized to a weighted graph, distance = L1 distance between the sorted normalized-Laplacian eigenvalue vectors divided by 100.
2. D2: as D1 with the sample's own top-100 words.
3. D3: cosine similarity of each top-100 word's +-1 context vector, same spectrum and norm.

If none reproduces .0017 to .0171 to the last digit, the blind pass is reported as not reproducing, and the reviewed code's definition is then adopted and judged.

## Deciding rows

| Row | Target | Bar |
|---|---|---|
| section word counts | Herbal A 4,094; Herbal B 2,808; Bathing B 6,796; Pharma A 3,161; Stars B 10,836 | equal; no other section of 2,500 words or more |
| ten pair distances | the table in `results/t051.md` | equal at 4 decimals, from unrounded values; a value within 1e-9 of a rounding tie is flagged |
| pair order | ascending as printed | equal |
| max Voynich | .0171 (Bathing B / Pharma A) | equal |
| call 1 | Herbal A, Herbal B, Pharma A, Stars B pairwise .0017 to .0051, as close as the closest Bible books (.0025) | follows from the values |
| call 2 | Bathing B stands apart, .0124 to .0171 | follows from the values |
| call 3 | max Voynich .0171 > Bible min .0025, so not more uniform (refuted) | follows from the values |

Not recomputed: Bible book distances (Latin, Italian, Vietnamese rows), taken as printed (min .0025, median .0106, .0100, .0102; max .0224, .0252, .0227; F046's .025 is the largest).

## Tolerances

- Counts and distances are exact: every value is a deterministic function of the text if the sample is the first words or the whole section.
- If the sample turns out to be a random draw, each distance is draw-based. Then it matches if within 4 sqrt(SE_t^2 + SE_o^2) + .00005. SE_o is the sd of my draws over sqrt(my draws), at least 200 draws. SE_t is SE_o sqrt(my draws / target draws), with the target's draw count taken from its code once read. Where a value sits at the floor, the pooled SE of the issue is used.
- The verdict rests on the 5 counts, the 10 distances, the order and the max. The three calls are checked after.

## Loader

- The committed loader (letters inside `{...}` kept) and the logged-era loader (letters inside `{...}` deleted, before T796) both run. T051 was logged on 2026-12-18; F046 is before F152. If the logged values reproduce only under the logged-era loader, that reading judges and the committed values are reported beside it.

## Verdict rule

supported if every deciding value matches and the calls follow; refuted if one fails under that reading, with a concrete case as `file:line` in `checks.csv`; undecided if a check cannot run.

## Outputs

`scripts/t1413_recount.py`, `scripts/t1413_compare.py` (with a negative control), `results/t1413/{plan.md, first_pass/, recount.json, checks.csv, unstated.csv, README.md}`. Two runs must be byte-identical.
