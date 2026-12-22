# T528: hands inside herbal B judged at the detectable 10% level

Written before any control run and before any hand-labeled scoring. Nothing in this plan comes
from a hand-labeled look at the Voynich beyond what T520 recorded (T520 never scored it).

## Hypothesis

Hands 2 and 3+5 in herbal B differ by a glyph habit of 10% or more: how often the pen shaped `o`
against `a`, how many strokes went into a run of `e`, which glyph closed a line.

## Data and estimator

ZL3b-n.txt only (sha256 bf5b6d4a...ccafc, identical to the archive copy). Same 32 herbal B pages
(hand 2: 20 in D4 E8 F4 G4; hand 3: 6 in Q; hand 5: 6 in F4 H2) and 377 lines as T520.
Estimator: T520's context-adjusted, leave-page-out page values and Welch-t statistics, imported
unchanged from `t520_line_hands.py` (not edited). Pages stay whole in every null.

## Four habits (statistic = squared Welch t, hand 2 vs hands 3+5)

| Habit | Page value | Statistic |
|---|---|---|
| o | observed - expected rate of `o` | t^2 of that column |
| a | observed - expected rate of `a` | t^2 of that column |
| erun | mean (run length - expected) of `e` runs | t^2 |
| final | observed - expected share of each final-glyph class (>= 3% of lines) | sum of t^2 over classes |

`o` and `a` are the two columns of T520's `oa` matrix scored one at a time (T520 summed them).

## Controls, run first, output kept (20 draws each, T520's seeds)

Draw 12 of the 32 pages at random as the planted group. Plant in them, recompute page values,
test against 20,000 page relabelings (12 vs 20).

- `o`->`a` at f = .10 (each `o` in the planted pages becomes `a` with probability f). Scored for `o` and for `a`.
- `e` run lengthened by one `e` at f = .10.
- line-final glyph (any, not `m`) turned into `m` at f = .10.
- f = 0 negatives for every habit on the same draws.
- Exploratory only, labeled: f = .15 and .20 for erun and final, to show where they become detectable. Not used in the rule.

**A habit passes** if at f = .10 its planted p < .01 in >= 18 of 20 draws and at f = 0 p < .01 in at most 1 of 20.
A habit that fails drops out of the Bonferroni family, recorded here before scoring. Expected from
T520's control (not a prediction I rely on): `a` passes; `o`, `erun`, `final` may fail.
**If the `a` control (the rule's planted o-to-a) fails, report that and do not score the Voynich.**
The Voynich is scored only for the habits that passed.

## Scoring

Primary: hand 2 (20 pages) vs hands 3+5 (12 pages), 100,000 page relabelings (seed 7, as T520),
p = (1 + #null >= obs) / (N + 1). Family: the habits that passed their control.
Yardstick: for each of quires D, E, F, G, the hand-2 pages of that quire against the other hand-2
pages, z against 20,000 relabelings inside hand 2 (T520's design). The primary effect must beat the
largest of the four yardstick z in the same habit.

## Decision rule (fixed now)

- **Favored**: the `a` control passed, some controlled habit has p < .0025 and its z beats every
  single-quire split of hand 2 in that habit.
- **Refuted (for habits >= 10%)**: every controlled habit has p > .2.
- **Undecided**: anything else, including p < .0025 matched by a quire split, or p between .0025 and .2.
- **Control-failed**: the `a` control fails; the Voynich is not scored.
Threshold: .0025 = .01/4, as the task states. If fewer than 4 habits pass, the Bonferroni level for
k habits would be .01/k; I report that as a sensitivity row but the verdict uses .0025.
A habit that fails its control cannot count toward favored or refuted; its p is shown, labeled.

## Hand-quire confound (stated, not removed)

Hand 3 is only in quire Q; hand 5 only in F (4 pages) and H (2); hand 2 in D, E, F, G. Hand and
quire (hence also herb subject, gathering of parchment and time of writing) are nearly aliased: a
signal could be a hand, a quire, or a day's session. "Beats every single-quire split of hand 2" means
the effect is larger than a one-quire difference within one hand, not that it is a hand. Exploratory
and descriptive, not in the rule: exact (quire, hand) block relabeling null; hand 5 vs 2 inside
quire F (70 relabelings, smallest p .014); hand 2 vs 3 and 2 vs 5 separately.

## Effect size (descriptive)

Observed hand 2 minus hands 3+5 mean page value per habit, converted to "planted f equivalent" with
the mean shift in the planted control at f = .10 (linear scaling). Labeled exploratory.

## Mechanism

A 15th-century scribe's pen: how his hand closed or opened the bowl of `o` versus `a`, how many
loops he gave an `e` run, and which stroke ended a line. A planted 10% o-to-a stands for a hand
that wrote one `o` in ten as `a`.
