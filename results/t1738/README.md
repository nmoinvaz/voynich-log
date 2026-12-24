# T1738: recount of T434l (F504)

**Verdict: supported.** All 94 deciding values match, both controls pass, and the call
follows: the manuscript's CI upper bound is below the bar in ZL (.000 < .047) and IT2a
(.010 < .054).

| Value | Report ZL | Recount ZL | Report IT2a | Recount IT2a |
|---|---:|---:|---:|---:|
| paragraphs | 398 | 398 | 513 | 513 |
| lone last words | 0 | 0 | 2 | 2 |
| W | .000 | .000 | .004 | .004 |
| pours, W0 | .087 | .089 | .086 | .089 |
| widow pour, Wc | .013 | .005 | .021 | .019 |
| bar | .050 | .047 | .054 | .054 |

The recount's draw-based values use its own seed (1738) and lie within tolerance.

## What ran

From the worktree root, each under `nice -n 10`, all exit 0:

    python3 scripts/t1738_recount.py pours        > results/t1738/blind_pours.txt
    python3 scripts/t1738_recount.py manuscript   > results/t1738/blind_manuscript.txt
    python3 scripts/t1738_convention.py pours     > results/t1738/pours.txt
    python3 scripts/t1738_convention.py manuscript > results/t1738/manuscript.txt
    python3 scripts/t1738_convention.py replay    > results/t1738/replay.txt
    python3 scripts/t1738_checks.py               # writes checks.csv

`pours`, `manuscript`, `replay` and `checks.csv` were each produced twice and compared
with `cmp`: identical. `pours` and `manuscript` are also identical under
PYTHONHASHSEED 0 to 4. The controls (`pours`) ran before the manuscript step.

## Blind pass

Committed before any T434 code was read. It used wider paragraph rules (700 ZL, 706 IT2a
paragraphs) and found W .004 in both, with pours at .087 to .142. Its widow pour moved
every lone word up, so Wc was 0. The call was the same. The differences are in
`unstated.csv`.

The blind script's pull-up line (`lines[-2] += lines.pop()`) stores the joined line one
place too early. It leaves W unchanged and is kept as committed. The first convention run
had the same line and `replay` stopped on it (exit 1); it was fixed, and `pours` and
`manuscript` came out byte-identical to before.

## Exploratory

`replay` uses the reviewed seed and random-number order. Run after the results were
seen, it gives the report's values. It reuses the recount's own code.

## Text slips

None changes the verdict. The three failing rows in `checks.csv` are not deciding.

1. results/t434/summary.md:37 says that in short-ending **A** paragraphs the two lines
   above the last are .91 / .91 of earlier lines. .911 / .909 are the ZL values for all
   short-ending paragraphs, A and B. A alone is .847 / .865 (ZL, n 15) and .884 / .878
   (IT2a, n 23).
2. results/t434/t434l.md, addendum: the line above a short last line in A is given as
   .87 in ZL. It is .8647, which rounds to .86.
3. results/t434/t434l.md:3 and the summary.md row say pours keep the line widths. The
   code adds uniform noise of up to one mean word plus one to each width and rescales it
   to the stream. It also uses K=5 for the fit pour, and drops paragraphs with any
   unclear token or drawing gap. None of this is in the report.
4. "Never leaves" (summary.md:45, F504) sits beside 2 of 513 lone last words in IT2a.
