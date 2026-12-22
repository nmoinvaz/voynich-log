# T700: are items 9 and 11 shared by every hand?

Item 9 (marks behave like letters) cannot be scored hand by hand: no hand passes the power gate. In item 11, the last word's fit (F) is positive in hands 1, 2 and 3 in ZL3b. The break's indifference to the next word (G) cannot be scored hand by hand.

The F result is weak support for item 11. Greedy filling of natural-language text also clears F's bar (see below), so F alone does not separate fitting from plain line filling. G does that, and G is untestable per hand.

## What was tested

The plan, plants, gate and rule are in [plan.md](plan.md), committed before any per-hand value. ZL3b-n decides, IT2a-n is beside. Hand is the page's `$H`. A hand is testable for a statistic when 16 of 20 plants at half the pooled ZL effect are positive.

Verdict per statistic: untestable under two testable hands, shared if all testable hands are positive, one hand's if only one is, else mixed.

## Verdicts

| Item | Statistic | ZL3b testable hands | ZL3b | IT2a testable hands | IT2a |
|---|---|---|---|---|---|
| 9 | plume to next word | none | untestable | none | untestable |
| 9 | plume to nearby plumes | none | untestable | none | untestable |
| 9 | loop to nearby loops | none | untestable | none | untestable |
| 11 | G | none | untestable | none | untestable |
| 11 | F | 1, 2, 3 | shared | 2 | untestable |
| **9** | | | **untestable** | | untestable |
| **11** | | | **shared, on F only** | | untestable |

## Gate, plants positive of 20 (half / full strength)

| Statistic | Reading | Hand 1 | Hand 2 | Hand 3 | Hand 5 | A without 1 |
|---|---|---|---|---|---|---|
| plume, next word | ZL3b | 3 / 15 | 3 / 16 | 5 / 20 | 0 / 0 | 0 / 0 |
| plume, next word | IT2a | 2 / 15 | 3 / 15 | 3 / 18 | 0 / 0 | 0 / 0 |
| plume, nearby | ZL3b | 0 / 0 | 0 / 0 | 0 / 3 | 0 / 0 | 0 / 0 |
| plume, nearby | IT2a | 0 / 2 | 0 / 1 | 0 / 2 | 0 / 0 | 0 / 0 |
| loop, nearby | ZL3b | 0 / 0 | 0 / 9 | 0 / 5 | 0 / 0 | 0 / 0 |
| loop, nearby | IT2a | 0 / 0 | 0 / 10 | 0 / 7 | 0 / 0 | 0 / 0 |
| G | ZL3b | 2 / 4 | 1 / 5 | 2 / 8 | 3 / 5 | 7 / 7 |
| G | IT2a | 1 / 2 | 1 / 6 | 0 / 4 | 3 / 4 | 6 / 10 |
| F | ZL3b | 19 / 20 | 18 / 20 | 19 / 20 | 9 / 12 | 11 / 15 |
| F | IT2a | 12 / 20 | 17 / 20 | 15 / 20 | 1 / 7 | 12 / 15 |

Hand 4 has under 50 paragraph lines. False positives at plant strength zero are in plan.md.

## Per-hand values

Descriptive wherever marked with a star (hand untestable). "+" meets the statistic's own threshold.

### ZL3b

| Hand | Plume next, gap in points (z) | Plume nearby O/E (z) | Loop nearby O/E (z) | G (95% CI), bar | F (95% CI), bar |
|---|---|---|---|---|---|
| 1 | +4.7 (4.2) +* | 1.14 (5.6) +* | 1.03 (-0.1)* | -.19 (-.54, +.17), .29 +* | .17 (.12, .26), .06 + |
| 2 | +8.4 (4.0) +* | 1.06 (1.0)* | 1.11 (2.5)* | -.27 (-.55, +.03), .26 +* | .25 (.18, .31), .09 + |
| 3 | +11.8 (5.0) +* | 1.13 (2.5)* | 1.16 (4.3)* | +.11 (-.18, +.42), .28* | .25 (.19, .31), .08 + |
| 5 | +1.5 (0.2)* | 0.97 (-0.2)* | 1.01 (0.2)* | +.52 (+.31, +1.07), .26* | .39 (.32, .93), .10 +* |

### IT2a

| Hand | Plume next, gap in points (z) | Plume nearby O/E (z) | Loop nearby O/E (z) | G (95% CI), bar | F (95% CI), bar |
|---|---|---|---|---|---|
| 1 | +5.9 (4.9) +* | 1.14 (5.5) +* | 1.02 (-1.4)* | -.24 (-.58, +.11), .31 +* | .16 (.11, .25), .07 +* |
| 2 | +8.4 (4.0) +* | 1.05 (2.3)* | 1.10 (2.4)* | -.11 (-.39, +.20), .27 +* | .23 (.19, .28), .09 + |
| 3 | +11.5 (4.8) +* | 1.11 (2.7)* | 1.16 (4.6)* | +.16 (-.14, +.46), .27* | .17 (.10, .29), .06 +* |
| 5 | +1.5 (0.2)* | 0.97 (0.4)* | 1.08 (0.4)* | +.41 (+.23, +1.03), .43* | .40 (.31, .94), .16 +* |

T383a's own next-word z (the 7.4 of STRUCTURE item 9, no plant, descriptive), hands 1, 2, 3, 5: ZL3b 4.4, 2.0, 4.4, 0.4; IT2a 4.8, 1.2, 3.3, 0.5. Its threshold is 5.

![per-hand values against thresholds](t700.svg)

## Hand 1 against Currier A without hand 1

Not testable for any statistic. The rest of A has 80 paragraph lines, and its G and F bootstraps rest on too few pages to mean much.

## F under greedy filling (exploratory, after scoring)

F of the five greedy pours of T434a on each hand's lines (`explore_greedy_f.json`):

| Reading | Hand | Manuscript | Latin | Italian | German | Naibbe | Timm |
|---|---|---|---|---|---|---|---|
| ZL3b | 1 | .17 | .16 | .16 | .12 | .08 | .07 |
| ZL3b | 2 | .25 | .17 | .19 | .14 | .09 | .09 |
| ZL3b | 3 | .25 | .20 | .23 | .17 | .09 | .13 |
| IT2a | 1 | .16 | .17 | .14 | .14 | .08 | .09 |
| IT2a | 2 | .23 | .17 | .17 | .13 | .12 | .13 |
| IT2a | 3 | .17 | .19 | .20 | .14 | .09 | .13 |

T434b's bar sits between the Naibbe and Timm threshold and fit pours, so a greedy pour can clear it. Against Naibbe and Timm, the Voynich-like streams, every hand's F is higher. Against natural-language pours, hand 1 is level, and hand 3 is too in IT2a.

## Limits

- G is an absence. At half strength its plant lands just under the bar, so the gate could hardly be passed. It also fails at full strength (2 to 8 of 20 in hands 1 to 3).
- The F plant uses T434b's fit rule with 5 candidates. At full strength it reaches F = .16 on pooled ZL, not the manuscript's .22.
- The plume and loop z values depend on the permutation seed by about ±.3. Hand 1's 5.6 and 5.5 for nearby plumes sit close to the threshold of 5.
- T389's panel has no function for items 9 or 11. The functions of T619, T383a, T434a and T434b are imported unchanged.
- The "Lines" column of the gate tables in plan.md counts all paragraph-type lines. The score files count P0 lines only. The statistics are the same.

## Reproduce

From the research archive, with `W` the worktree and one thread per library:

```sh
for phase in repro calibrate "gate ZL3b" "gate IT2a" "score ZL3b" "score IT2a" greedy; do
  uv run -q --no-project --with numpy python -I -B $W/scripts/t700_hands.py . \
    ~/Source/voynich-log/dl/bible $W/scripts ~/Source/voynich-log/dl $W/results/t700 $phase
done
python3 -I -B $W/scripts/t700_report.py $W/results/t700 score
python3 -I -B $W/scripts/t700_graph.py $W/results/t700
```

The whole run takes under 15 minutes on two processes.

## Open leads

- G per hand needs more than a hand's 700-odd line pairs. A pooled B-hands against hand 1 contrast has the same problem in hand 1.
- F's threshold should be set above the greedy pours before F is read as fitting on its own.
- The plume's next-word gap is twice as large in hands 2 and 3 as in hand 1. This is descriptive and needs its own registered test.
- T434g, i, k and l were not split by hand.
