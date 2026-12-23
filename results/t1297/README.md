# T1297: independent recount of T636 (#900)

**Verdict: supported.** All 37 deciding values match under the reviewed code's
parse conventions. The observed counts and labels are exact, and the expected
counts and ratios are within 3 Monte Carlo standard errors. All 276 exact pool
expectations, directed pairs included, equal T636's to 3 decimals.

| Cell | ZL3b O / E | IT2a O / E |
|---|---:|---:|
| A within, by type | 10 / 17.854 | 11 / 18.376 |
| B within, by type | 52 / 49.665 | 51 / 50.524 |
| B across, by type | 31 / 28.971 | 33 / 32.335 |
| B across, by page | 31 / 30.160 | 33 / 32.300 |
| B across, merged roles | 101.485 | 106.483 |

E here is the mean of 20,000 draws.

## First pass

The blind pass used my own reading of the open parse steps and is kept in
`blind/`. Under it 19 of the 37 deciding values failed, among them A within
(9 and 10 pairs for 10 and 11) and B within in ZL (53 for 52). The labels did
not change. The differences come from the parse steps in `unstated.csv`.

## Failing checks under the judged reading

3 of 1,049 rows, none deciding. All are planted detections in A, in results/t636/tables.md.

| Line | Cell | T636 | Recount |
|---|---|---:|---:|
| 19 | ZL3b A page across | 2 | 0 |
| 26 | IT2a A page within | 19 | 20 |
| 27 | IT2a A page across | 9 | 1 |

On lines 19 and 26 my count is 0 or 20 of 20, so the planned tolerance is zero.
It was not changed. All three cells keep their pass or fail status.

Exploratory, after the results (`exploratory_plants.csv`): in IT2a A page across,
a planted count of 2 has p = 0.0129 on 20,000 draws, just above the 0.01 cut.
About 42% of plants give 1 or 2 pairs. A 2,000-draw estimate below 0.01 would
give a count near T636's 9. I did not rerun T636's script to confirm this.

## Unstated steps

T636's plan refers to T586 for the order, pairs, opening alphabet and gallows
set, and does not restate the parse. `unstated.csv` gives each effect.

- A line's opening is the first sign of its first word written only in a to z.
  A word holding `?`, `@nnn;`, an apostrophe or a capital is skipped, so the
  opening can come from a later word.
- A locus marked `@` starts a paragraph, as `<%>` does.
- `<$>` is ignored. A paragraph ends only at the next start or page.
- A line with no usable word is dropped, and its paragraph mark with it.
- Only pages named `f<number>` are read, so `fRos` (Currier B) is left out.

The first point changes observed counts. The first, second and last change
expected values.

## Departures from the plan and the issue

- Two summary rows were recoded after the first pass. The README's statement on
  unmodified detections now uses the planned tolerance for counts, not an exact
  match. F714's two-decimal ratios are now checked against tables.md, not
  against my draws with an unplanned 0.005 allowance. Neither row decides.
- Run on the Mac with Python 3.14, not on surface-laptop-4 with 3.10.
- T636's script was read, not run.

No text slip was found in T636's plan, README or tables, or in F714.

## Commands

From the worktree root, each under `nice -n 10`. All exited 0.

```sh
python3.14 -I -B scripts/t1297_recount.py ~/Source/voynich-log/dl/ivtff . OUT
python3.14 -I -B scripts/t1297_unstated.py ~/Source/voynich-log/dl/ivtff results/t1297/unstated.csv
python3.14 -I -B scripts/t1297_explore.py ~/Source/voynich-log/dl/ivtff results/t1297/exploratory_plants.csv
```

The recount ran twice and `cmp` found `checks.csv`, `counts.csv` and the printed
output identical. `--blind` selects the first pass's parse. The four gallows,
paragraph, locus and swap rows at the end of `unstated.csv` were added by hand.
