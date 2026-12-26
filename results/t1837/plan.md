# T1837 plan: change table groups only for each line's first word

Issue #1445. Written before any value it judges. A build task: it writes our own cipher text only and decodes nothing.
The manuscript gets no verdict.

## Scribe

T1833's arm (a) (`scripts/t1833_scribe.py`, imported), changing only which words take the line's table group.

- Base: T535's combined scribe with every F606 setting unchanged: h .4, r .05, f .08, q .70 (B) / .50 (A), deck s 2,
  modification rate .25. Plaintext: Latin Bible, `vx.bible`, the first 60,000 words; 56,000 letters used. Layout:
  T535's page and paragraph skeleton of ZL3b, languages A and B.
- Group order, G 3, from T1833 (`results/t1833/fit.json`): `beta3+gamma2|beta1+gamma1|alpha+beta2`. Nothing is fitted.
- The paragraph's first line takes the first group, each new line the next, wrapping after 3. The next paragraph
  restarts at the first group.
- A paragraph's first line has one gallows before its first word, as in T1833. It carries no letter.
- **First word of a line:** written from the line's group, as arm (a) writes every word (group deck, group spellings,
  and the fallbacks of T1833 amendment 2).
- **Every later word:** written as T535 writes it, from all six tables, with T535's own deck, chart and habit.
- A word that overflows the line is written again for the new line, now as its first word. The discarded try was a
  later word and keeps what it drew from T535's deck, as in T535.
- **Fusion (chosen here).** A fused piece is part of the word it joins. A piece fused onto a line's first word is
  therefore written from the group. A piece fused onto a later word is not.

`scripts/t1837_scribe.py` copies T1833's line cycle with one added switch: no word takes the group, only the first
word does, or every word does. Everything else is T1833's code by import.

## Measures

As T1833 computes them (its `run_job`, unchanged), per text:

- the 12 traits of T448's scorecard, with misses against the same bands;
- T549's four line-above traits, among them opening MI z inside paragraphs;
- T586's directed opening pairs and gallows-after-gallows O/E, and opening MI for all pairs and for line 1 to line 2;
- edge coupling (the scorecard's edge MI excess);
- the share of letters the fixed key reads back, gallows head stripped.

The fixed key is T535's reader, unchanged.

## Runs

Held-out seeds 700 to 704 in B and A: 10 texts of this scribe. T535 and arm (a) are not rerun: their values at the same
seeds are read from `results/t1833/t1833.json`. The positive controls check that this harness still gives them.

`PYTHONHASHSEED=K nice -n 10 python3.14 -P -s -B scripts/t1837_scribe.py REPO BIBLES WORK DL results/t1837 DL STAGE`,
at most 2 processes. STAGE is `control` or `run`. The `run` stage runs twice, at PYTHONHASHSEED 0 and 1, and its outputs
must be byte-identical. T1833 found no value that moved between those two.

## Controls, run first, output committed before any text of this scribe is made

| # | Control | Pass bar |
|---|---|---|
| 1 | Positive: this harness with no word taking the group (and no head), seed 700, B and A | lines and layout byte-identical to T535's own code at the same seed; every value equal to `t1833.json` `t535`, seed 700 |
| 2 | Positive: this harness with every word taking the group, seed 700, B and A | lines and layout byte-identical to `results/t1833/a_{L}_seed700.*`; every value equal to `t1833.json` `a`, seed 700 |
| 3 | Negative, opening instrument: arm (a)'s saved seed 700 text with line order shuffled inside each paragraph, 20 shuffles (`neg 0` to `neg 19`), B and A | mean absolute T549 opening MI z at most 2 |
| 4 | Negative, edge instrument: T535's seed 700 text with word order shuffled inside each line (`neg 0`), B and A | absolute edge MI excess at most .01 |

The issue's brief asks for controls 1 and 2 in B. A is added. A failed control stops the run as control-failed, and no
text of this scribe is scored.

## Reading the hypothesis

The brief calls this a build task with no verdict, and also asks for a verdict under the plan's rule. The rule below
judges only the issue's hypothesis about our own scribe. It says nothing about the manuscript. The bars are chosen
here, from T535's and arm (a)'s values already published by T1833.

Each is judged per language, on the median of seeds 700 to 704.

| Half | Holds when |
|---|---|
| H1, keeps the opening tie | T549 opening MI z at least 2 (T535: -0.7 B, 0.5 A; arm (a): 4.3, 2.5) |
| H2, leaves T535's traits nearly as they were | edge MI excess at least .9 of T535's median, and median misses at most T535's plus 1 |

| Verdict | When |
|---|---|
| supported | H1 and H2 hold in both languages |
| refuted | H1 fails in both languages, or H2 fails in both |
| mixed | anything else |
| undecided | a language has fewer than 3 of 5 writable seeds |
| control-failed | a control fails |

All other measures are reported beside T535, arm (a) and the manuscript, and judge nothing.

## Abstain

A text that cannot be written (plaintext used up) is reported as undecodable and left out of its median.

## Output

`results/t1837/`: `plan.md`, `controls.json`, `controls.md`, `t1837.json`, `t1837.md`, `t1837.svg`, `README.md`, and the
held-out texts. Scripts: `scripts/t1837_scribe.py`, `scripts/t1837_graph.py`, `scripts/t1837_twice.sh`.
