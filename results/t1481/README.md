# T1481: recount of T305

**Verdict: supported.** All 59 compared values match, 29 of them deciding, and the control gate (PASS)
and the call (refuted) follow. Under the reviewed conventions and seeds the values match to the last
printed digit, so no tolerance was needed. checks.csv has no failing row.

The call is fragile to the path search. See "Exploratory".

## Independence

The first pass was not fully blind. A faulty text filter printed about the first 60 lines of
scripts/t305_seriate.py, not only its docstring: the imports, the constants, line_lengths, d2_matrix,
cos_matrix, plen and the start of the path search (details in plan.md). Read d2 and cos agreement with
that in mind. The second pass follows the reviewed code, read after the first pass was pushed. It
reimplements those conventions and imports no project module.

## First pass

| Value | T305 | First pass |
|---|---:|---:|
| sheets | 23 (same names) | 23 |
| chance | .172 | .172 |
| cos + path R | .230 | .117 |
| cos + spectral R | .512 | .452 |
| binding rho, p | .435, .038 | .341, .113 |
| same-quire neighbors of 22 | 3 | 4 |
| quire M cos: shortest, nesting rank | 1-4-2-5-3, 36 | 1-4-2-5-3, 36 |
| quire T cos: shortest, nesting rank | 1-6-5-4-2-3, 45 | 1-6-5-4-2-3, 45 |

d2 and both simulated controls were not attempted: the report and task row do not state the features
or the scribe.

## Run

From the worktree root, with the research archive at ~/Source/voynich-research (its ZL3b file is
byte-identical to the one in the data folder), at nice -n 10, one process.

    python3.14 -I -B scripts/t1481_blind.py ~/Source/voynich-log/dl
    env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1481_recount.py ~/Source/voynich-research <scratch>/run1
    env PYTHONHASHSEED=1 python3.14 -B -s scripts/t1481_recount.py ~/Source/voynich-research <scratch>/run2
    cmp <scratch>/run1/checks.csv <scratch>/run2/checks.csv
    cmp <scratch>/run1/run.txt <scratch>/run2/run.txt
    python3.14 -B -s scripts/t1481_explore.py ~/Source/voynich-research results/t1481/explore.txt

Exit codes are 0. The first attempt at the first-pass script exited 1 on the quire M and T step (my
script looked for those quires among the herbal sheets); it was fixed before anything was committed.
The two recount runs are byte-identical under different hash seeds; one run takes 32 s.

## Exploratory (after seeing results; not part of the verdict)

The logged Voynich R comes from a search that does not reliably reach the shortest path. Below, the
restart seed applies to the Voynich and the 20 negative runs alike.

| Starts | Seeds | Voynich cos + path R | Negative runs at or above | Call |
|---|---|---|---|---|
| 50 | 0-19 | .037 (11 seeds), .230 (6), .267 (1), .338 (1), .669 (1) | 0 to 20 | 18 refuted, 2 supported |
| 2000 | 0-2 | .037 | 18 | 3 refuted |

The two "supported" seeds are 0 (R .669, p .048) and 9 (R .338, p .048). The logged order of one half
has length 17.80943; a shorter one, 17.80935, exists. With 2000 starts the call is still refuted, and
R .037 is below chance.

The full-text order behind the exploratory binding value also depends on the seed: binding |rho| runs
from .341 to .456 over the same 20 seeds (run.txt).

The positive control's split-half R, .680 against a .5 bar, is a mean of five values from .21 to 1.00,
about 1.2 standard errors above the bar. Other scribe seeds were not tried.

## Unstated steps

See unstated.csv.

## Text slips and overstatements

No printed number is wrong.

- results/t305_seriate.md:23 and F307 (findings.csv) give cos + path R .230 as the shortest-path
  result without saying it moves with the restart seed.
- results/t305_seriate.md:1 and the T305 row (tasks.csv) say the units are whole sheets. B4 is one
  surviving leaf (f13), shown as "B4 (f13-f13)".
