# T907: independent recount of T889's recipe head order

Verdict: **supported.** Every decisive number reproduces: counts exactly, expectations to 1 decimal,
p within Monte Carlo error. T889's verdict (undecided) follows from the recounted numbers by its rule.

Reader: results/t889/plan.md, README.md and the T889 rule in tasks.csv. T889's script was opened only
after the first full count, and only to read off unstated parse steps. No code was imported from it.

## Result

| Reading | Quantity | Recount | T889 |
|---|---|---:|---:|
| ZL3b | heads n / line-2 m | 292 / 292 | 292 / 292 |
| ZL3b | S, E_S | 42, 25.349 | 42, 25.349 |
| ZL3b | L, E_L | 21, 15.507 | 21, 15.507 |
| ZL3b | D | +11.158 | +11.158 |
| ZL3b | p_high (S) / p_D | .00032 / .0325 | .00040 / .0323 |
| IT2a | heads n / line-2 m | 298 / 291 | 298 / 291 |
| IT2a | S, E_S | 41, 24.389 | 41, 24.389 |
| IT2a | L, E_L | 21, 16.261 | 21, 16.261 |
| IT2a | D | +11.758 | +11.758 |
| IT2a | p_high (S) / p_D | .00031 / .0251 | .00023 / .0244 |

Recount p: two seeds of 4,000,000 draws each, pooled. Both seeds agree to 1.5e-5. T889 used 100,000
draws, so its p_high carries a Monte Carlo error near 6e-5; the differences (8e-5 each) sit inside 3 sigma.
All 8 descriptive-arm rows (one-unit key, second-word placebo, herbal A page heads, page-break matches)
also reproduce. checks.csv: 0 failing rows of 60 (20 decisive).

E_S, E_L, S, L, n, m and D are exact. Only p_high, p_low and p_D depend on draws, and none sits near a bar
(p_high bar .005; p_D bars .01 and .05; recount .025 to .033).

## Verdict by the rule's order (recounted)

Not reversed (p_low .9998). Supported needs p_D <= .01 in both: no (.0325, .0251). Explained-by-control
needs p_D > .05 in both: no. Refuted needs S not passing: no. So undecided, as T889 states. The gate
(margin plant, unsorted Naibbe, Timm pours) was not recomputed; it needs the Naibbe encoder and T795
texts and is outside this task's rule.

## Unstated steps (unstated_steps.csv)

The plan leaves 15 steps open. Two were read wrongly on the first pass and changed to the reviewed
code's convention: apostrophe kept as a unit, and bench gallows read as ch at the leading position only.
Neither moves S, L or D; the apostrophe moves the one-unit arm's ZL expectation (67.96 against 68.66)
through one word, fc'hhdar at f115r, which T889's code reads as c' and a drop-the-apostrophe reading as ch.
This is a plan defect, not a failing check. sensitivity.csv shows what each step moves:

- Leading gallows not dropped: S 42 / E 31.3 and D +4.7 in ZL, D +1.8 in IT2a. The step carries the result.
- Key length: one unit D +12.1 / +9.7; three units S 15 against 7.2, D +5.3 / +3.8.
- Brace contents, comma splitting, [a:b] second reading: E moves under 0.1; [a:b] raw moves D to +12.4.

## Controls (run first, kept in work/controls.json)

Key function by hand on 12 words (12 of 12); sorted synthetic list S 237 against E 4.7; shuffle mean
4.72 against exact 4.69 (4,000 draws, bar 0.5; plan.md said 20,000 draws and 2 decimals, a looser check than planned). One hand-table error of my own on the first run (the table, not the function)
was fixed before any scoring.

## Failing cases

None. No file:line to report.

## Files

scripts/t907_recount.py (parse, counts, null), scripts/t907_sens.py, scripts/t907_checks.py;
results/t907/plan.md, checks.csv, unstated_steps.csv, sensitivity.csv, work/ (counts.json, arms.json,
keys_*.json, controls.json, null.log).

## Run

    cd ~/v/vr && nice -n 10 uv run --no-project --with numpy python -I -B ~/w510/scripts/t907_recount.py \
        ~/w510/dl/ivtff ~/w510/results/t907/work 4000000 [controls|count|arms|null]
    nice uv run --no-project --with numpy python -I -B ~/w510/scripts/t907_sens.py ~/w510/dl/ivtff ~/w510/results/t907/sensitivity.csv
    nice uv run --no-project python -I -B ~/w510/scripts/t907_checks.py ~/w510

Four processes at nice 10; the whole null takes about 1 minute. The scripts read only the ivtff folder.
