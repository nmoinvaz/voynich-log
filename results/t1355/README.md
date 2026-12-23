# T1355: independent recount of T184 (hands 2 and 3, herbal B pages)

## Verdict: supported

Under the reviewed script's conventions, every deciding value matches and the call follows.

| Row | T184 value | Own value | Tolerance | Result |
|---|---:|---:|---|---|
| Hand-2 pages | 20 | 20 | exact | match |
| Hand-3 pages | 6 | 6 | exact | match |
| Word JS (bits) | .478 | .478471 | exact to 3 digits | match |
| Null mean | .425 | .424791 (exact over all 230230 splits) | +/- .0044 | match |
| p | .005 | .004975 (200 draws, seed 1355, k = 0); exact p .000743 | floor = floor; exact p < .01 | match |
| Call: differ if p < .01 | differ | differ | | follows |

Tokens: 2337 hand-2 and 532 hand-3. Null SD .01374; exact maximum .5010.

No call depends on Monte Carlo draws. The null mean and p come from enumerating all
C(26,6) = 230230 splits. T184's 200-draw p sits at the floor because the exact p is
.00074. A 200-draw run lands on the floor in 859 of 1000 replications, so the floor
value is typical, not lucky.

Extra check, after reading the script: replaying its seed-5 shuffles over my own page
counts prints null mean .425327 and p .004975, the same values T184 reports.

## Unstated steps

The T184 section gives only the page set, "JS of word distributions", and "200 random
splits". Everything else came from the script, read after the counts were frozen.

| Step | Reviewed code's convention | Effect on the numbers | Plan defect |
|---|---|---|---|
| Lines used | Locus code letter `P`, numeric line id (`t130_133.py:15`) | none on these pages (the one `@Lp` label line is on f41v, hand 5) | yes, unstated |
| Word filter | keep only words matching `[a-z]+` (`t130_133.py:20`): drops words with `?`, `@nnn;`, apostrophes, digits | decisive: JS .4785 with it, .4792 if only `?`/`@` words go, .4818 if none go | yes |
| `[a:b]` | first alternative (`t130_133.py:17`) | second alternative moves JS by under .0003 | yes |
| `{..}` | content kept (`t130_133.py:19`) | dropping the group moves JS by about .005 | yes |
| `,` | splits words like `.` (`t130_133.py:19`) | decisive: `.` only gives JS about .53 | yes |
| `<->` | word break (`t130_133.py:17`) | none tested | yes |
| `<~>` | removed, no break (`t130_133.py:19`) | .0002 | yes |
| Glyph units, apostrophes | words become glyph tuples (`vx.glyphs`); apostrophe words dropped by the filter | none on whole-word JS | yes |
| JS | bits, equal weights, half sum (`t156_161.py:100`) | natural log would scale values by .693 | yes |
| Null | `random.Random(5)`, in-place reshuffle of the page pool, 200 draws | seed not reported | yes |
| p | (1 + #{null >= real}) / 201 | same printed value under k/N at k = 1 | yes |
| Hand and section | `$H`, `$I` from the page header; language `$L=B` | page counts 20 and 6 agree | no |

The comma and word-filter rows change the result by more than the match tolerance, so
T184's text alone cannot reproduce .478. Someone who split on `.` only would get about
.53 and call the report wrong.

## Frozen counts

`counts_frozen.csv` holds observed counts and JS for 128 convention cells and was hashed
(`freeze.txt`) before the reviewed script was read. No git commit was possible (commit
nothing). No cell in the grid gave exactly .478. The closest, .4763 and .4790, differ in
the word filter. The reviewed filter was added as `q=strict` and `tilde=remove` after
the freeze, which the rule allows ("take the reviewed code's convention").

## Files

- `scripts/t1355_recount.py`, `scripts/t1355_replay.py`
- `results/t1355/plan.md`, `freeze.txt`, `counts_frozen.csv`, `checks.csv`, `replay_seed5.txt`
- `cell_*.txt`: full output for the reviewed cell and for my pre-set primary cell

Two runs of the reviewed cell are byte-identical (`cmp`).

## Limits

- Hand-3 has six pages, about 530 tokens. The p value rests on few pages (as F186 says).
- The match shows T184 follows from its rule and script. It does not show the hand
  difference is not a topic difference between plants.
