# T1644 plan: independent recount of T1633

Issue #1247. Written and pushed before any count.

## Target

T1633 (`results/t1633/` on `origin/runs/i1236-t1633` at 97db06db): pooled over T1619's 12 substitution
classes, GC2a's mid-line drift gives Q = 96.99, p = .0001, so the task is `supported`.

## Read before the counts

- `results/t1633/`: `README.md`, `plan.md`, `control.md`, `score.md`.
- `results/t1619/` at 3ad9b6ba: `README.md`, `plan.md`, `pairs.md`, the head of `pairs.json`.
- `results/t1607/plan.md` at 14af6c4c.
- The T1607, T1619 and T1633 rows of `tasks.csv`, and the bodies of #1210 and #1222.
- Outside the issue's list: `results/t1600/plan.md`, because T1607's plan defers its loader and statistic to
  it, and the data file `results/t442/t442b_tables.json`, the v101 table.

No `t1633`, `t1619`, `t1607`, `t1600` or `t442` script is opened, imported or run until the counts are
committed.

## Exposure

- I read `results/t1600/plan.md` and `results/t1607/plan.md` in T1623.
- I wrote T1623 and T1638, which use their own twins and loader. Neither bears on T1619's classes.
- A `tasks.csv` search also printed the start of the T1600 to T1602 rows.

## Method

`scripts/t1644_recount.py`, new code, Python 3.10 standard library, one process, below-normal priority.

- Loader: paragraph loci (`@P`, `+P`, `fRos` in). Words split at `.`, `,`, `<->`, `<~>`. `[a:b]` reads `a`.
  Brace characters are removed and their content kept; comments and apostrophes are removed.
- GC2a: a word with `?` or `!` is dropped, then each unit (`@nnn;` or one character) is read through the
  `GC` table. A word whose rendering holds `?` or has an unmapped unit is dropped. A line needs 4 kept words.
- Units, rightwardness, D, length-stratified difference: T1600's plan.
- Twins and classes: T1619's plan, rebuilt from counts and compared with `pairs.json`.
- Null: 10,000 within-line shuffles, `random.Random(1633)`, one stream per file, all classes at once.
  Population SD. p = (1 + shuffles with Q at or above observed) / 10001, compared as integers.
- Beside it, the exact null SD of each D and the exact correlations, from the permutation formula.
- Control: T1619's move probability by 20-step bisection, then 6 joint rounds of p x .03 / achieved over 200
  calibration copies with random signs. 20 planted, 20 unplanted, and 20 at T1619's p. Seeds start `1633:`.
- Two runs under `PYTHONHASHSEED` 0 and 1, compared byte for byte.

## Tolerances

`t` is T1633's value and `o` is mine. Every draw count is 10,000 shuffles unless stated.

| Row | Rule to match |
|---|---|
| Line and token counts, class lists, twin lists | equal |
| D per class, 4 places; strokes share 6 of 7 | equal as printed |
| z per class (GC2a) | within 4 * sqrt((t^2 + o^2) / 20000) + .005 |
| Q, both split Q, IT2a Q | within 4 * sqrt(2) * SE + .005, with SE^2 = 2 * sum_cd z_c^2 z_d^2 rho_cd^2 / 10000 |
| p = .0001 (all four) | at the floor, SE from pbar = (hits_t + hits_o + 1) / 20002; else binomial; plus .00005 |
| Planted and unplanted counts of 20 | SE from each share; pooled pbar = (t + o + 1) / 42 at 0 or 20; plus half a count |

## Rows that decide

1. GC2a and IT2a line and mid-line token counts, eligible classes and twin lists.
2. The 12 GC2a values of D and of z.
3. GC2a Q and p; the two split Q and their p.
4. IT2a class count, Q and p.
5. Planted and unplanted counts, and the gate (at least 18 and at most 1) on my own run.
6. The call: `supported` if my p is below .01, `refuted` above .05, `mixed` otherwise.

Not deciding: the null's mean, percentiles and maximum (a maximum has no usable standard error), move
probabilities, achieved sizes, shares of Q, leave-one-out p, length-stratified differences, IT2a D and z.

## Verdict

`supported` if every deciding row matches, the gate passes and the call follows. `refuted` if one fails, with
the case. `undecided` if a check cannot run, or if the two runs differ.
