# T1342 · Independent recount of T678 (#945)

Verdict: **supported**. All 19 deciding rows pass, and the call follows: ZL3b hands 1, 2 and 3 each
have z >= 2.326, so line-final m is shared. This holds under the reviewed code's convention. The
report and plan alone do not give the numbers: see the unstated steps.

## Deciding values

| Reading, hand | T678 excess | Recount | T678 z | Recount | T678 95% | Recount | Line-end tokens (both) |
|---|---:|---:|---:|---:|---|---|---:|
| ZL3b 1 | +.076 | +.0769 | 9.9 | 10.77 | .059 to .100 | .056 to .101 | 893 |
| ZL3b 2 | +.126 | +.1261 | 19.7 | 20.10 | .092 to .164 | .093 to .158 | 830 |
| ZL3b 3 | +.241 | +.2414 | 23.3 | 22.75 | .209 to .270 | .216 to .278 | 631 |
| IT2a 1 | +.081 | +.0803 | | | | | |
| IT2a 2 | +.139 | +.1378 | | | | | |
| IT2a 3 | +.242 | +.2415 | | | | | |

Lines, tokens, line-end tokens and planted counts match exactly for every hand in both readings,
hand 5 and A-1 included. All other rows of `checks.csv` pass too. The z tolerance is wide (2.0 to 4.1
for hands 1 to 3), as the issue's rule gives it for 500 draws. Exact hypergeometric excess and z, with
no draws, are in `recount.json`. The gate was not rerun (out of scope), so the three 20-draw gate
numbers of F779 are marked `out of scope`.

## Order of work

| Step | Commit |
|---|---|
| plan.md, before any count | 569da26c |
| First counts (`first/`), before reading any T678, T375 or T668 code | ab99ec67 |
| Judged recount under the code's convention | this commit |

The first pass got 16 of the 18 deciding values wrong, chiefly the line-end tokens and the excess. Its
call was also shared.

## Independence

This session had no memory of T678's code. A memory note headed "T678 outcome" exists; only its
heading was seen, in a search, and it was not opened. The search for T678's row in tasks.csv also
printed the rows of T689 to T692, which mention f115r; f115r has no `$H` and is dropped either way.
The judged script `scripts/t1342_reviewed.py` imports no reviewed code.

The issue names surface-laptop-4 and Python 3.10. The coordinator's brief moved the run to the Mac
mini with Python 3.14.

## Unstated steps

None of these is in t678.md, T678's plan.md, the task row or F779. `unstated.csv` sets each one alone
back to the first pass's choice and shows the effect per hand. Ranges are over ZL3b hands 1 to 3.

| # | Reviewed code (judged) | First pass | Effect of the first-pass choice |
|---:|---|---|---|
| 1 | Last word of a paragraph-final line is left out | line-end | line-end tokens +14% to +37%; excess +.003, -.010, -.046 |
| 2 | Line-initial words are mid-line | left out | excess -.0014 to -.0018 |
| 3 | A word before a drawing gap is a third position | mid-line | excess -.002 to +.0002 |
| 4 | Expected share from mid-line words only, 0.5 added per final glyph; heads never mid-line dropped | line-end and mid-line together | excess -32% to -37%; line-end tokens +26% to +38% |
| 5 | One-glyph words left out; ch sh cth ckh cph cfh are one glyph | kept, head is all but the last character | excess -.001 to -.005 |
| 6 | Words with `?`, `@nnn;` or an apostrophe dropped | kept | excess -.001 to +.002 |
| 7 | `<~>` removed, joining two words (6 in ZL3b) | word break | none |
| 8 | Pages without `$L` dropped | kept | hand 3 only: +2 tokens, excess +.0006 |
| 9 | Each reading's own `$H` and `$L` headers | ZL3b's for both | none |
| 10 | Every resample centered with the same shuffle seed | fresh draws per resample | bounds move by up to .015 on hands 1 to 3 |

No single step changes the call: z stays at 9.8 or above in every alternative for hands 1 to 3.

Step 4 sets the size of the headline numbers. The excess is measured against mid-line use of the same
head, so it is not an excess over the head's use overall.

Step 10 was found after the first judged run, which failed two non-deciding rows: IT2a A-1's interval,
+.217 to +.266 against +.230 to +.248. A-1 is two pages (f58r, f58v), so each bound is one page drawn
twice. With one shuffle seed that draw has one value; with fresh draws the percentile picks the tail of
the 20-draw noise. With the code's convention both rows pass. No deciding row depends on it.

## Text slips in T678's files

No slip changes a number.

1. `results/t678/plan.md:7` says the hand comes from ZL's `$H` header. `scripts/t678_hands.py:104`
   reads each reading's own header. The two files agree on every page.
2. `findings.csv:780`, controls, gives "hand 5 and A-1 5/20". That is ZL3b only. IT2a has 3/20 and
   1/20 (`results/t678/plan.md:30-31`).

## Commands

From the repository root, `IVTFF` = `~/Source/voynich-log/dl/ivtff`.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1342_recount.py IVTFF results/t1342/first` (twice) | 0, 0 |
| `nice -n 10 python3.14 -I -B scripts/t1342_reviewed.py IVTFF results/t1342` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1342_reviewed.py IVTFF SCRATCH` (second run) | 0 |
| `cmp` of checks.csv, recount.json, unstated.csv between the two judged runs | 0, 0, 0 |
| `cmp` of first/checks.csv and first/recount.json against their rerun | 0, 0 |
