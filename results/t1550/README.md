# T1550: independent recount of T145

Verdict: **supported**. All 28 deciding checks pass under the reviewed code's conventions. The call
follows: chant staff lines are not Voynich-like (ratio 1.02 against a 0.9 bar).

| Text | Units | Real | Shuffled (seed 1550) | Ratio | p |
|---|---:|---:|---:|---:|---:|
| Cantus staff lines | 2,853 chants | 20.7% | 20.3% | 1.02 | .896 |
| Voynich A | 114 pages | 4.7% | 12.2% | 0.39 | .005 |
| Voynich B | 82 pages | 8.3% | 14.4% | 0.58 | .005 |

With the reviewed code's own shuffle seed (7) the rebuild returns the report's tuple digit for
digit: 1.0218554023342048, 0.9601990049751243, 2853. The committed loader is the one that matches.
No loader change is needed.

## Independence

- Before the plan, one command printed the whole of scripts/t142_143.py instead of its docstring.
  It holds no chant code. It showed the within-page shuffle, 200 draws, seed 8 and a 4-line page
  filter. The blind pass used neither the filter nor the seed. It is not fully blind for T127's
  measure.
- One search also showed rows and three README command lines beyond the allowed reading (listed in
  plan.md).
- The reviewed rebuild imports no repository script. The reviewed code was read, not run.

## Blind first pass

first.json was pushed before the code was read. It does not reproduce the chant values: it counted
every Volpiano chant with 2 or more lines (38,050 chants, real 22.4%, ratio 1.00, p .88). It gave
the same call. Voynich: A 4.6% (ratio .38), B 8.1% over 83 pages (ratio .56).

The report, the task row and F155 do not state the 20,000-chant sample or the 4-line minimum. All
unstated steps are in unstated.csv. The variants and the 20 sample seeds there were run after the
values were seen and are exploratory.

## Text slips

- results/t093_094_145_146_148.md lines 54-55: the column headed "Chants" (line 51) holds page
  counts for the Voynich rows.
- results/t093_094_145_146_148.md lines 49-57 and findings.csv line 156 (F155): "2,853 chants" is
  what a 20,000-chant sample leaves after dropping chants under 4 lines. Neither says so. All
  chants give 9,293.
- tasks.csv line 146 (T145) says staff lines are Volpiano 7. The code also loses a 7 that sits next
  to a 6 (missing music): 2,853 chants against 2,889.

## Runs

    nice -n 10 python3.14 -I -B scripts/t1550_recount.py ~/Source/voynich-log/dl > results/t1550/first.json
    nice -n 10 python3.14 -I -B scripts/t1550_reviewed.py ~/Source/voynich-log/dl results/mx_chants.json results/t1550 > results/t1550/toggles.txt

Each ran twice with exit code 0. `cmp` found first.json, checks.csv and judged.json identical. No
value depends on set or dict order, so no hash-seed spread was run. The chant rows built from the
CSV equal the tracked cache results/mx_chants.json in ids, order and melodies.

SHA-256:

- ZL3b-n.txt `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`
- cantus/csv/chant.csv `9acc94cec70c61d594f89cb886084a572582959584f093a1ffa6b7c9dad7f828`
