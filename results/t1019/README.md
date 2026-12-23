# T1019: does an independent recount reproduce T918's page-half clumping?

Plan `plan.md` (sha256 in `plan.sha256`), written before any count. Addendum `plan_addendum.md` (hash in
`plan_addendum.sha256`), written after pass 1 and before pass 2. Scripts: `scripts/t1019_recount.py`,
`scripts/t1019_checks.py`, driver `scripts/t1019_run_all.sh`. Standard library only, 1 process, under 2 s per run.

## Verdict: supported

Rebuilt from the plan, README and #521 rule, without T918's code, the Currier B correlations reproduce.

| reading | types (T918 / here) | r (T918 / here) | r to 3 decimals |
|---|---|---|---|
| ZL3b | 412 / 412 | .0659 / .0659 | .066 = .066 |
| IT2a | 424 / 424 | .0133 / .0133 | .013 = .013 |

The residuals of the 20 most and least clumped types per reading in `results/t918/types.csv` match to 4 decimals
(40 of 40). Pages, tokens, types, fRos tokens, dropped words, gap marks, doubtful commas and the group sizes in
`reader.csv` all match under pass 2. `checks.csv`: 0 failing rows; two boundary-tie notes marked `info`.

Pass 1 took the plan literally and already gave the same types and the same r to 6 digits. Pass 2 adds the reviewed
code's conventions, read after pass 1 was stored. It changes labels and tallies only, not a number in the verdict.
Two runs of the whole chain gave byte-identical CSV and JSON files.

The verdict needs no Monte Carlo draws: it rests on type counts and r. T918's p values (2,000 shuffles) were not
recomputed, and T918's own call (r at or below .08 in both) does not use them.

## Unstated steps (plan defects, not failing checks)

The "pass 1 here" column is what I chose before seeing a number. The last column is r (ZL3b / IT2a) if the step is
taken the other way, run with all other conventions as pass 2. Rows marked "same" were not varied.

| # | step the plan leaves unstated | pass 1 here | reviewed code | other reading, r ZL3b / IT2a |
|---|---|---|---|---|
| 1 | glyph units besides `ch`, `sh` | none | none (`ch\|sh\|[a-z]`) | cth ckh cph cfh as units: .068 / .018, fails |
| 2 | response regressed | D | D | log D: .083 / .025, fails; ZL3b would sit above T918's .08 line |
| 3 | n in the n columns | the half's tokens | the half's tokens | both halves pooled: .060 / .009, fails |
| 4 | what "across the types" counts for glyphs and pairs | each type once | each type once | token-weighted: .060 / .004, fails |
| 5 | column scaling | none | none | standardized spelling columns: .065 / .012, fails |
| 6 | tie at pair rank 40 (13 vs 13 in ZL3b, 14 vs 14 in IT2a) | alphabetical | `(-count, pair)` | reverse: .0664 / .0134, still passes |
| 7 | page that opens the first half | first page | first page | same (swapping halves cannot change r) |
| 8 | D as ratio of sums over groups | ratio of sums | ratio of sums | same |
| 9 | ridge weight in the loss | w | w | same |
| 10 | locus mark and `[x]` without colon | colon required | colon optional | same on these files |
| 11 | order of cleaning | tags first | gaps, `[a:b]`, tags, braces, commas | same words |
| 12 | `$H=@` on f115r | group `S@` | group `SNone` | same grouping, label differs |
| 13 | scope of the dropped, gap and comma tallies | every P line | P lines on A and B pages | pass 1 gives 295/752/2463 (ZL3b), 80/779 (IT2a) |

Rows 1-5 move r by .001 to .018 and each breaks the 3-decimal match. The stated rule alone does not fix r to 3
decimals: a reader who reads rows 1-5 differently gets a different third decimal. That is the defect to report.
Row 13: the first P line outside A and B pages is `dl/ivtff/ZL3b-n.txt:2667` (f65v, no `$L`); IT2a is line 1664.
Row 12: `dl/ivtff/ZL3b-n.txt:8271` and `dl/ivtff/IT2a-n.txt:5302`.

The rows other than the reviewed convention are exploratory (run after the pass-2 numbers were known). Files:
`sensitivity.csv`.

## Limits

- Only the manuscript was recounted. The gate copies, nulls and the Bible, Timm and Naibbe controls were not
  re-run, so this says nothing about whether T918's gate could detect a planted habit.
- Pass 1 was not blind to the numbers: `results/t918/types.csv` and `results.csv` were open as targets. No T918
  script was read until pass 1 was stored.
- The check supports that the numbers follow from the rule. It does not test whether the rule suits the question.

## Files

| file | content |
|---|---|
| `plan.md`, `plan.sha256` | rule and method before any count |
| `plan_addendum.md`, `plan_addendum.sha256` | pass 2 conventions, with the code lines read |
| `pass1_*`, `pass2_*` | summary, per-type D and residuals, convention JSON |
| `exp_*` | exploratory variants |
| `checks.csv` | 52 checks against T918 outputs, with file:line for any row not passing |
| `sensitivity.csv` | r under each reading |
| `pass1_hashes.txt` | sha256 of pass 1 files when stored; the types files still match, the summary and JSON gained columns later |
