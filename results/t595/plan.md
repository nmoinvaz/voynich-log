## T595: two scribes (plan, fixed before generating)

Issue #211. Written and committed before any T595 text was generated. Registered run, no fitting.

This is not a blind design. Both scribes were chosen after their own runs were seen (T535, T581, T585, T593), on the
same plaintext and target. Only the pairing and the seeds are new.

### Hypothesis (the scribe's process)

Two men copy the same Latin Bible. Hand 1 (section A) has six tables, a deck and the chart on his desk and writes
without the pen habits. Hands 2 and 3 (section B) have four tables, the same deck and chart, lift the pen inside
entries, stop a word at two half-units and sometimes run on to three. One fixed pair of settings should then fit both
sections on fresh seeds.

Alternative: the split into two desks does not repair the misses; one section still falls outside the rule.

### Can the evidence go both ways?

Yes. A has missed types and singletons only mildly and B has missed singletons by 11% and median misses before, so
favored is not assured. Refuted needs A to lose coupling or types, which earlier A runs of this scribe did not do; it
is possible on fresh seeds but unlikely.

### Arms

| Arm | Section | Scribe | Seeds | Role |
|---|---|---|---|---|
| A | A | T535 as is: six tables, chart r2, s 2, h .4, f .08, r .05, q .50 | 980-984 | registered |
| A gamma2 | A | the same with the chart's r entry naming gamma2 (T585) | 980-984 | reported beside |
| B | B | T581: four tables, x .5, p_h .025, q .70 | 980-984 | registered |

Scripts: `scripts/t595_two_scribes.py` and `scripts/t595_report.py`. T535's, T585's and T581's code is imported
unchanged. Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
`PYTHONHASHSEED=0`, `python3 -P -s -B`.

### Controls, run first

1. The A scribe at seed 610 reproduces `results/t535/A_seed610` (lines and layout) byte for byte.
2. The B scribe at seed 910 reproduces `results/t581/B_seed910` (lines and layout) byte for byte.
3. The reader recovers at least 98.5% of the letters of both control texts and of every new text, and on B no spelling
   is shared between letters, no entry edge changes and no word passes its limit (A: the first two).

Any failure: control-failed. It is reported and nothing is compared with the Voynich.

### Decision rule (issue #211)

Registered arms only, seeds 980-984, per section:

- edge and R (T448 traits, their bands) in band on at least 4 of 5 seeds;
- median types per 10k and median singletons within 10% of the section's Voynich value;
- median split share of the whole section within 25%;
- median traits missed, of the 12 T448 traits: B at most 1, A at most 2.

- **favored**: all of these hold in both sections.
- **refuted**: A misses edge on at least 4 of 5 seeds, or A's median types are off by more than 25%.
- **undecided** otherwise.

### Reported, deciding nothing

The beside arm on the same measures. Split share at 4,000 words (T592: median over seeds of the median over its 20
random page draws) beside the Voynich's. Edge excess (`gates.py`), length CV, h2, near-repeat excess, the 12 traits,
per-seed miss lists and reader accuracy.

### Abstaining

Seeds are not replaced or added. A seed that writes no text (no unambiguous spelling, plaintext used up):
control-failed. Anything chosen after seeing results is labeled exploratory.
