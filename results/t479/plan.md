# T479 plan: each word is a number, the sum of its sign values

Written before any scoring.

## Hypothesis
Each sign has a secret value. The scribe has a table of values on the desk. To write one plaintext letter he writes a word whose values, plus a constant c, sum mod N to the letter's place in the alphabet. One word is one letter. Rolling over past N is the "accent count" of the user's idea, absorbed by mod N.

## What would falsify it
No language's trigram gain (real word order over words shuffled within the page) reaches half of its own control's gain, with at least 8 solvable languages.

## Signs, alphabet, model
- Signs: `cth ckh cph cfh ch sh` and single EVA letters. Paragraph text of ZL3b, Currier A and B apart.
- N = number of letters of the language (cleaned Bible text). Variant for Latin and Italian: N = 26, the value is the place in a-z.
- Letter trigram model (`t346_decode.LM`) built on the Bible after the first 30,000 words. Control plaintext comes from the first 30,000 words.
- Fitness: trigram log-probability of the decoded stream minus KL of the decoded letter shares from the language's (weight 1, as T347).

## Solver
The repo's Rust annealer solves token-to-letter maps, not value sums. A single-file Rust solver, `scripts/t479_sum.rs`, is written for this task. It does both:
- **Anneal:** 4 restarts x 300,000 moves on the values and c. A move sets one value, or raises one and lowers another by the same amount. Temperature 500 to 1 (total log-probability), then coordinate descent.
- **Beam:** values are fixed one sign at a time, signs ordered by how many words they complete, width 20,000, first 8,000 words, then coordinate descent on the whole stream.
The key with the higher fitness is kept. Both scores are reported.

## Controls
- **Positive:** secret values drawn uniformly in 0..N-1 (and c). Each plaintext letter is written with a word of the Voynich vocabulary of that language (A or B) whose sum is the letter, picked by its Voynich count. Values are redrawn if a letter has no word. Lines and pages copy the Voynich layout. Gate: Latin and Italian each recover >= 60% of letters, per layout. If not: control-failed, Voynich not scored in that layout.
- **Negative:** Timm's generated text (29 lines a page), solved the same way. It should show no gain near a control's. Voynich words shuffled within page are the baseline of every gain.

## Decision rule (T347)
- Gain = mean trigram log-probability per word, real order minus shuffled order, same solver.
- Candidate: a language's gain is >= .5 of its control's gain, and that share leads the next language by .2.
- Refuted: no candidate, with >= 8 solvable languages.
- Otherwise undecided. If only Latin and Italian are solvable, undecided, not refuted.

## Abstain
- Control below 60%: no score for that language and layout.
- If a control fails and the found key's fitness is below the true key's, the failure is the search's, and nothing is said about the Voynich.
- Further languages (the T347 list) are run only if Latin and Italian pass.

## Amendment 1 (after the first Latin control, before any Voynich or Timm scoring)
First solver (`control_first_solver.jsonl`): Latin A recovered 100%, Latin B 7% with a key of far lower fitness than the true one. A search failure. The annealer got 5% and 9%.

Diagnosis on the Latin B control: the beam reports the rank of the true key at each step. Two changes, both tuned on controls only:
- **Fitness.** Trigram log-probability minus KL favors a letter histogram proportional to the square of the language's when many words are scored without context. It is replaced by the likelihood of the words: trigram log-probability minus sum over letters of n(letter) x log(n(letter)/words). Each word is then one of the homophones of its letter.
- **Kicks.** After the beam's coordinate descent, reset 1-4 values at random, descend, keep what improves, stop after 200 tries without gain.

The gain stays the mean trigram log-probability, real minus shuffled. The fitness gain is reported beside it. All controls are rerun with this solver.

## Run notes
- The 14 further languages (German onward) ran without the annealer (`T479_RESTARTS=0`), the same for their controls and Voynich runs.
- Layouts A and B of those languages ran as separate processes. Some jobs ran longer than 20 minutes under machine load above 150.
- N = 26 variants are not counted as separate languages in the rule.
- `check.json` is exploratory, chosen after seeing the Czech A share.
