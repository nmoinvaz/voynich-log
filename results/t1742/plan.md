# T1742 plan: independent recount of T153's odd-spelling census

Reviewed: T153 (F148), `results/t153.md` and `results/t153_before_ligature_fix.md`. Runner has not opened `scripts/t153*` or anything it imports. Python standard library only. No draws are involved, so the whole census is deterministic.

## Hypothesis

T153's logged census (the task row's values, which equal `t153_before_ligature_fix.md`) follows from its stated rule when recomputed from ZL3b and IT2a:
"Odd = top 5% of words by bits per glyph; flag each word from its raw ZL and IT lines."

## What would favor it over the strongest alternative

Alternative: the census numbers are an artifact of undocumented choices (which lines count, how `{..}`, `[a:b]`, commas and `<->` are read, how IT is aligned, which model scores "bits per glyph"). Support needs the logged line and word counts and all twelve shares to match under one stated convention that was fixed before the match was tried. A match reached only after tuning a free choice to the logged values counts as "reproduces under X", and the tuned step goes in the unstated-steps table.

## What would refute it

Any deciding value that fails under every loader and convention tried, with a concrete case (word, locus, flag).

## Discrepancy already visible in the reports (before any count)

The task row's values equal `t153_before_ligature_fix.md` (34,271 words, threshold +1.53). The current `results/t153.md` prints different values (34,190 words, +1.54; any flag 60.2 / 44.7; ligature 7.3 / 0.5; IT differs 11.4 / 4.3; rare 1.0 / 0.2). The task row's loader is therefore the one where letters inside `{...}` were deleted (before T796). Deciding rows come from `t153_before_ligature_fix.md`. The current report's values are compared under the committed loader and not deciding.

## Deciding rows (all deterministic exact counts; tolerance = match at the last printed digit)

| Row | Logged (odd / other) | Tolerance |
|---|---|---|
| words matched | 34,271 | exact |
| odd threshold | +1.53 | exact to 2 decimals (see note) |
| alternative reading | 7.2% / 1.4% | each share rounds to the printed value |
| ligature or odd glyph dropped | 5.5% / 0.8% | same |
| rare glyph code | 1.3% / 0.3% | same |
| uncertain space next to it | 19.1% / 13.1% | same |
| IT reads it differently | 13.4% / 4.7% | same |
| any flag | 58.5% / 44.0% | same |

Not deciding (compared only): IT splits the line differently (37.9% / 33.6%); parts 2 to 4 of the report; the current report's numbers; the committed loader's numbers.

Note on the threshold: the score's origin (offset or scale) is not stated. The threshold row is deciding only if the score definition is read from the code; before that it is reported as my own value, and the census rows are judged on set membership (top 5% by rank), which does not depend on the offset.

Odd set size: top 5% of 34,271 = ceil(0.05 x N) words by score; ties at the cut are broken by (score, word, locus order) so the set does not depend on hash order. Hash seeds 0 to 4 are run to confirm.

## Controls (run first, output kept)

1. Positive control (flag counter): a synthetic ZL/IT pair with known planted flags (a planted alt reading, `{..}` ligature, `@NNN;` code, comma, IT word change, IT split change), counted by hand. My counter must return the planted counts exactly, and a clean copy must return zero flags.
2. Negative control: IT vs the same IT text must give zero "IT differs" and zero "split differs".
3. Rank invariance: shares for the top 5% under three scoring variants (A-by-A / B-by-B tables, one pooled table, B tables for all) are reported side by side to show how much the census depends on the unstated scorer.

If control 1 or 2 fails, nothing is scored.

## Unstated steps (my blind defaults, fixed before counting; replaced by the reviewed code's convention after `blind.csv` is saved)

| Step | Blind default |
|---|---|
| lines used | all ZL loci of paragraph type `P*` (P0 P1 Pb Pc Pr Pt); labels and ring text excluded |
| `[a:b]` | first reading kept |
| `{..}` | contents deleted (task's pre-T796 loader) |
| `@NNN;` code | counted as a word glyph `?`, flagged "rare glyph code" |
| `<->`, `<~>` | removed (word not split) |
| `.` and `,` | both split words; a word with an adjacent comma has an uncertain space |
| apostrophe | kept as a glyph |
| glyph units | `cth ckh cph cfh ch sh` single glyphs |
| scorer | glyph-bigram table with word start and end, per Currier language, add-0.5 smoothing; score = -log2 P(word) / glyph count; pages without `$L` use B's table |
| IT alignment | per line, `difflib` word alignment of ZL against IT; a ZL word not in a matching block is "IT differs"; unequal word counts are "IT splits differently" |

## Abstain conditions

- Control 1 or 2 fails: report control-failed, do not score.
- The logged counts (34,271 words) cannot be rebuilt by any loader: undecided.
- A deciding value moves with hash seed: report the spread; judge by the spread.

## Run commands (recorded in README.md)

`PYTHONHASHSEED=S nice -n 10 python3 -B scripts/t1742_census.py dl/ivtff OUT --variant AB pooled Ball` from the worktree root (python is run without `-I`/`-E` so PYTHONHASHSEED applies).

## Amendment after blind.csv was saved (labeled; nothing above was changed except the path in the run command)

`results/t1742/blind.csv` was written from the blind defaults above before `scripts/t153_odd.py`, `scripts/anomaly_map.py` or `scripts/t130_133.py` was opened. After that the reviewed code's conventions replaced the blind defaults (see `unstated.csv`) and the census was recounted by `scripts/t1742_reviewed.py`, my own code. Tolerances are unchanged: exact counts, shares equal at the printed digit, no draws.

Added deciding rows after reading: the odd threshold is deciding under the reviewed scorer. Part 2 (Dioscorides control gate) is compared as the gate outcome only; its numbers are not deciding.

Solver: not used. `git log -1 --format=%h -- solver` gives 94b523e7.
