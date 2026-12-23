# T1516: recount of T673 (word statistics of base-60 tables)

## Verdict: undecided

Every logged value replays, but the recount is **not blind**. The issue asks for
the counts to be made without `base60.py`. The whole script was read before any
count: a command meant to print a description at its top printed the whole file,
which has no quoted docstring. It was not imported or run. A file search before
the first pass also printed one line of `results/t655/new_findings.csv`, which
repeats the F752 values. The blind check cannot run for this runner; a runner
who has not seen the script or this folder could still run it.

## Non-blind replay

Separate code, Python standard library, following the script's stated steps.

| Check | Result |
|---|---:|
| Deciding values | 32/32 |
| All compared values and calls | 226/226 |

The Voynich (top 10 12.2%, H2 1.86) and Latin (10.2%, 3.25) both lie inside the
table ranges (.2 to 38.5%, 0 to 5.90), as F752 says.

Loader: the script's own loader, which deletes `{...}`, is the only committed
version and is the one judged. With brace letters kept the Voynich row is 37,858
words, 8,376 types, 12.1%, H2 1.87, same word twice .79%.

## Commands

From the branch root, `ZL` = `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`,
`LA` = `~/Source/voynich-research/voynich_phase28/data/source_texts/latin.txt`.

```sh
nice -n 10 python3.14 -I -B scripts/t1516_count.py ZL LA results/t1516/counts.csv
nice -n 10 python3.14 -I -B scripts/t1516_check.py results/t1516/counts.csv \
  early/2026-12-18-scratchpad/base60_result.md findings.csv results/t1516/checks.csv
```

Both exit 0. Each was run twice; `cmp` found the outputs identical. The first
run of the counting script failed (the tens-letter list was too short) and was
fixed before any output existed.

| Input | SHA-256 |
|---|---|
| ZL3b-n.txt | bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc |
| latin.txt | b02e2bf8f01fc2b155e9e3ea9f7f99c39bafccca7ba9b4e5e5ad493743cbef6d |

Unstated steps are in `unstated.csv`.

## Text slips

- `early/2026-12-18-scratchpad/base60_result.md:1` says "37,958 words each". The
  six sine rows have 27,000 or 10,800.
- `early/2026-12-18-scratchpad/base60.py:38` takes the integer part mod 60, so
  the last sine row (value 60) is written with integer digit 0.
- `early/2026-12-18-scratchpad/base60.py:55` writes degrees 60 to 90 as one sign.
  Those are outside base 60 and give the 91 types of the sine rows.
- `early/2026-12-18-scratchpad/base60.py:66` labels as "whole number" a word made
  of two digits (or of the rest of the row), not one whole number.
- `findings.csv:753` (F752) gives "H2 0-5.90". The 0 is the default at
  `base60.py:15` for one-glyph words, which have no glyph pairs to measure.

## Exploratory

Seen after the results: without the three no-pairs rows the lowest table H2 is
.31, and both the Voynich and Latin stay inside the range.
