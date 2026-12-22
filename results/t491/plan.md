# T491 plan: Tironian word signs, stronger matcher, specificity control (fixed before scoring)

## Hypothesis and scribe's process
The scribe copies Latin. For each of the commonest words he writes one memorised sign from a list on
his desk, as with the Tironian *et*. The sign stands where the word stood. So the commonest Voynich
words should keep the neighbours that the commonest abbreviated-Latin words keep.

## Data, profiles and score
As T454 (`scripts/t454_tironian.py`, imported): top 30 word types; references are the whole Latin
Bible (after the control stretch) and Pliny, heavily abbreviated, cut to the line lengths of the
layout scored; profiles of standardised neighbour counts inside a line; objective
sum(cosine) - 0.5 sum|ln f_source - ln f_reference|; score S = mean cosine of the best matching.

## Matcher (`scripts/t491_match.c`)
200 starts (frequency rank, then 199 random). Each is a simulated annealing of 20,000 swaps
(temperature .3 to .003, geometric), finished by best-swap descent. The same matcher and seed score
every source and every shuffle. The settings were chosen on synthetic random matrices only.

## Null and p
The same optimised S on 299 copies of the source with words shuffled within each line.
p = (1 + copies with S >= observed) / 300. A text **beats** a reference if p < .01.

## Controls (all run and reported before any Voynich scoring)
1. **Recovery.** A Latin Bible stretch outside its reference, words relabeled by a random code, at A
   and at B line lengths: at least 50% of the top 30 recovered at both.
2. **Specificity.** No meaningless text beats either reference:
   - Timm's generated text, poured into A lines and into B lines (it has 10,832 words, so B is partial);
   - the T455 table walk on main (`results/t455/A_s06_jump`, `B_s06_jump`), in its own layouts.

   Eight tests in all. One beat fails the control.

Either control failing: **control-failed**, and the Voynich is not scored.

Descriptive: the p of the relabeled Latin of control 1 against the shuffle null.

## Verdict rule (from the issue)
- **Favored** if Voynich A and B each beat both Latin references (p < .01).
- **Refuted** if p > .2 for both references in both A and B.
- Otherwise **undecided**.

## Abstention
If the relabeled Latin does not itself beat the null at both sizes, the test has no shown power and a
refutation is replaced by undecided. A pass would not be a reading: matched pairs would be
exploratory.
