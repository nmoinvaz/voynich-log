# T1531: recount of T730

**Verdict: supported.** All 264 compared values pass, 132 of them deciding. The gate outcomes
(untestable for both partners in both readings) and the call (untestable, control-failed) follow.

| Value | T730 | Recount |
|---|---|---|
| ZL3b units / pages | 47 / 46 | 47 / 46 |
| IT2a units / pages | 44 / 42 | 44 / 42 |
| ZL3b (i) observed / expected / p | 3 / 3.0 / 1.0000 | 3 / 3.0 / 1.0000 |
| ZL3b (ii) observed / expected / p | 9 / 9.0 / 1.0000 | 9 / 9.0 / 1.0000 |
| Plant completed, each partner and reading | 0 of 20 | 0 of 20 |
| ZL3b reference observed / expected | 224 / 213.2 | 224 / 213.2 |
| ZL3b reference interval / p | .96 to 1.14 / .1646 | .962 to 1.138 / .1647 |

## Blind pass

The first pass (blind.json, committed before any reviewed code past its top docstring was opened) gave 46 units on 45 pages
on ZL3b (45 on 43 on IT2a) and a reference of 204 against 206.9. It did not match. Both partners
were still at or next to expectation, no plant completed and the call was the same. The differences
come from the steps in unstated.csv, which the report and task row do not state. The deciding
comparison uses the reviewed code's conventions (judged.json, checks.csv).

## What ran

Python 3.14 standard library, one process, nice 10. Each exit code was 0.

```sh
python3.14 -I -B scripts/t1531_recount.py ~/Source/voynich-log/dl/ivtff results/t1531/blind.json
python3.14 -I -B scripts/t1531_judged.py ~/Source/voynich-log/dl/ivtff . results/t1531
python3.14 -I -B scripts/t1531_unstated.py ~/Source/voynich-log/dl/ivtff results/t1531/unstated_effects.json
```

The blind pass run twice is byte-identical. The judged run repeated under PYTHONHASHSEED 0 to 4
(`env PYTHONHASHSEED=K python3.14 -B -s`) gave byte-identical judged.json and checks.csv each time.
A second run of the effects script is byte-identical.

The committed loader keeps letters inside {...} and reproduces the logged values, so no older loader
was needed.

## Limits

- The logged values were known to the runner before the count (plan.md lists what was read).
- unstated_effects.json changes one step at a time from the reviewed convention. It was run after the
  comparison and does not enter the verdict.
- The count tolerance for 0 of 20 allows 4 trials. The recount's counts are exactly 0.

## Text slips in T730's files

1. results/t730/t730.md:22 and :63. The reference row's "Pages" (390, 348) counts strata of (page,
   fifth, parity). The pages are 41 and 37.
2. Same rows. The interval resamples those strata, not whole pages as results/t730/plan.md:20 says for
   the statistic. By page it is .95 to 1.15 (ZL3b) and .89 to 1.17 (IT2a). No verdict changes.
3. results/t730/notes.md:5, copied to t730.md:100. "They do not pair above expectation, as in T708."
   T708's mid-line total was above expectation (2492 against 2412.9, p .0157; IT2a p .0021), and its
   call was mixed. Only the subset on T730's pages is not above it.
