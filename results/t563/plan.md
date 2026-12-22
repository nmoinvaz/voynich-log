# T563 plan: registered rerun of the inner pen-lift dose test

Issue #179. Written before any T563 text was generated or scored.

## Hypothesis (the scribe's process)

As T562: between two table entries the scribe lifts his pen by the glyph he just wrote (p_f .85, p_o .3). Between the
two halves of one entry he lifts by habit, with chance p_h. If that inner habit drives edge coupling, raising p_h alone,
on the same tables and deck, raises edge coupling, R and split share together. T562 saw this on seeds 770-774 (rho .969
everywhere) but was control-failed: one A text read 98.93%, under its 99% bar. Its rho values were exploratory.

## What changes, and what does not

`scripts/t563_inner_lift_rerun.py` is `t562_inner_lift_dose.py` with five substitutions, listed in
`diff_vs_t562.txt`: seeds 780-784 (was 770-774), reader bar .985 (was .99), and the title and output names, and the ZL3b path (t459_hands hardcodes a macOS path; here `dl/ivtff/ZL3b-n.txt`, byte-identical to the archive copy). No
generation, reading, scoring or decision code differs. T562's script is not edited. The edge/R/split measures, doses
{0, .05, .1, .2}, sections A and B, settings and plaintext are T562's (see `results/t562/plan.md`).

The bar is fixed at 98.5% for every text before any T563 text exists. It is not tuned afterward: T562's A texts read
98.9-99.3%, so the new bar sits below that range.

## Controls, run first (as T562)

1. p_h 0 on seed 680 reproduces `results/t546/cell/{B,A}_seed680` byte for byte, lines and layout.
2. p_h .1 on seed 750 reproduces `results/t557/between_{B,A}_seed750` byte for byte, lines and layout.
3. The reader recovers the recorded share on those four texts (each must also be at least 98.5%).
4. T518's three classifier controls pass.
5. The reader recovers at least 98.5% of the letters on every one of the 40 texts.
6. No shared spelling between letters on any table and no changed edge on any text.

Any failure is control-failed; the rule is then not applied. A failure of 1-4 stops before any dose text.

## Rule

Per section, Spearman's rho (ties by mean rank) between p_h and each measure over the 20 (dose, seed) points:
edge (`gates.edge_excess`, bits), R (T448), split share.

- favored: rho > .7 for all three measures in both sections;
- refuted: rho < .3 for edge in either section;
- undecided: otherwise;
- control-failed: a control fails.

T448's own edge trait is reported, decides nothing.

## Can the evidence go both ways?

Yes in principle, but T557 and T562 already showed the rise, so a favored result is the expected outcome. It would
say the inner lift moves these three measures in this scribe model on fresh seeds. It would not say the model
matches the Voynich or that the manuscript was written this way. Neither measure reaches the Voynich values together
in T562; any such comparison here is exploratory.

## Abstaining

Seeds are not replaced or added. Anything chosen after seeing results is labeled exploratory.
Run: `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B`, two worker processes.
