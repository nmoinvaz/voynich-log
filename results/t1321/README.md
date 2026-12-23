# T1321: recount of T375's corrected line-end letter forms (#924)

## Verdict: supported

Under the reviewed code's convention all 70 deciding checks pass and both calls follow: `m` is a line-end
form in ZL3b and IT2a, and its recurrence before stems is undecided. 302 checks were made; one fails and
it does not decide.

The recurrence call is not robust. It holds under T375's unstated null shuffle and not under the other
natural one, and the IT2a half of it is a coin flip on the seed.

## The one failing check

| File and line | Value | T375 | Recount | Tolerance | Deciding |
|---|---|---:|---:|---:|---|
| `results/t375/t375_ZL3b-n.corrected.md:30` | ZL start side, `s` line z | 23.9 | 21.1 | 1.91 | no |

The tolerance was fixed before the counts and is unchanged. Exploratory, added after the checks: in 200
further batches of 500 draws the z averaged 21.4 with sd 0.69, and none reached 23.9. The matching excess
(+0.090) passes. The likeliest cause is an unlucky draw of the null sd, but that is not shown: T375's own
draws were not rerun here.

## What the calls rest on (IT2a and ZL, `noise.csv`, exploratory)

| Value | All 100,000 draws | sd of a 500-draw z | Bar | Batches at or above the bar |
|---|---:|---:|---:|---:|
| IT2a `m` stem z | 2.999 | 0.115 | 3 | 103 of 200 |
| IT2a `y` line-end z | 4.644 | 0.163 | 5 | 3 of 200 |
| ZL `m` stem z | 2.593 | 0.101 | 3 | 0 of 200 |

- IT2a's "supported" (z 3.1) depends on the seed. ZL's "undecided" does not.
- T375's `y` in IT2a (z 4.9, excess +.022) is close to being a second form. It rarely crosses the bar.

## Unstated steps

`unstated.csv` lists each one. Its numbers use 2,000 draws per row, so z values differ slightly from
`checks.csv`. Those that change a call:

| Step | Reviewed code | Other reading | ZL `m` stem z | IT2a `m` stem z |
|---|---|---|---:|---:|
| (reference) | | | 2.59 | 2.94 |
| null shuffle | line-end, stem and mid-line words shuffled together | each position against mid-line only | 4.10 | 4.86 |
| smoothing | add 0.5 to the expected counts | plain counts | 2.90 | 3.28 |
| stem pages | every `<->` | herbal pages only | 2.96 | 3.05 |

- The blind first pass (`blind.json`, `blind.log`) shuffled each position against mid-line only, unsmoothed.
  It gave `m` stem z 3.5 (ZL) and 4.0 (IT2a), which would read "supported: recurs before stems" in both.
- Its token counts did not match (ZL 2,674 and 621 against 2,581 and 577).
- Other steps the report does not state: only pages with Currier A or B; words with unreadable signs are
  removed; one-glyph words are left out; mid-line includes first words and words after a gap; the gap vs
  line correlation is taken on uncentred excess.

## Text slips

- `tasks.csv:376` (T375's row) still states the old rule: the stem excess vector correlating with the
  line-end vector at z >= 3. The corrected reports use each form's own stem z. Under the row's rule ZL
  (correlation z 4.2) would be supported, not undecided.
- `results/t375/t375_ZL3b-n.corrected.md:54` and `t375_IT2a-n.corrected.md:54` call the rule "fixed before
  the run" and then say it was corrected after a code review.
- Line 3 of both reports says excess is observed minus expected. The tables also subtract the null mean and
  the expected counts carry add-0.5 smoothing; neither is said.
- Line 5 of both reports gives the gap vs line correlation on uncentred excess above a table of centred
  excess.

## What ran

Python 3.14 standard library, one process at nice 10, from the worktree root. All exited 0.

```sh
python3.14 -I -B scripts/t1321_recount.py ~/Source/voynich-log/dl/ivtff results/t1321/blind.json
python3.14 -I -B scripts/t1321_reviewed.py . ~/Source/voynich-log/dl/ivtff results/t1321 > results/t1321/reviewed.log
python3.14 -I -B scripts/t1321_noise.py ~/Source/voynich-log/dl/ivtff results/t1321/noise.csv
```

The first two were each run twice with byte-identical outputs. The noise run was run once.

## Limits

- Out of scope: the Latin and planted controls and the undo check.
- Before the counts, a search of the ledgers also printed rows F383, F388, F467, F738, F904, F1095, T621 and
  T1208, which quote T375 numbers. No t374 or t375 script, or other file in `results/t375/`, was opened
  before the blind pass was pushed.
- The pairings match only under the reviewed code's definition, which the report does not give.
- `checks.csv` also marks the stem z of `r`, `d`, `y` and `n` (ZL) as deciding, where the plan named their
  excess. All pass.
