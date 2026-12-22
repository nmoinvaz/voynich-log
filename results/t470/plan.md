# T470: long and short signs (issue #86)

## Hypothesis
The scribe's desk holds a sign table for plain letters ("short" signs) and for common letter pairs and word
endings ("long" signs, like the Latin shorthand marks for -us, -um, -que). He writes each plaintext unit as a
whole Voynich word or as one half of a word, picking among several spellings (the T423 family). Long signs
would even out word lengths.

## Plaintext alphabet (per language)
Counted on the Bible training text only (after the 30,000 held-out words), words cleaned as before.
- 10 long endings: the commonest strings of 2 or 3 letters at word end. They are used at word end only.
- 10 long pairs: the commonest letter pairs anywhere within words that are not among the 10 endings. Used anywhere.
- Every single letter stays in the alphabet.

Tokenizing, longest first: take the longest listed ending that the word ends with, then read the rest left to
right, taking a listed pair where one starts and a single letter otherwise. A symbol is its letter string, so a
pair that equals an ending would be one symbol (the rule above prevents duplicates).

## Model and solver
- Letter model: back-off n-gram of order 4 over symbols (alphabet about 43, table about 27 MB). Order 5 would
  need about 1.2 GB per process and is not used.
- Units: T423's mdl segmenter (its Naibbe control selected it), seed and layout as T423.
- Solver: the T347 Rust annealer. Base setting: 8 restarts x 4M moves (T423's). One stronger setting, used only
  if both Latin and Italian fail at base: 32 restarts x 16M moves (T446's size, one start).

## Scoring
Each solved symbol is expanded to its letters. Per known token, credit is the longest common subsequence of the
decoded and true letter strings, divided by the longer of the two lengths, summed over tokens
(sum lcs / sum max). This does not reward guessing long symbols. Exact-symbol accuracy is also reported.

## Positive control (first, this Mac, at most 2 processes)
Held-out Bible text in the extended alphabet, coded into Voynich B word halves with T423's homophonic control.
Latin and Italian. Pass if Latin or Italian reads at >= .60 of letters. If neither does at the stronger setting,
the verdict is control-failed and neither the other languages nor the Voynich are run.
Also reported: the model score of the true plaintext against the score of the solved text, to tell a search
failure (truth scores higher) from a model failure (solved text scores higher).

## Full run (fleet, only if the control passes)
Control for 16 languages (a language is solvable at >= .60), then Voynich A and B and Timm's text for the
solvable ones; share = Voynich gain (real order minus words shuffled in page) / control gain.
- Candidate if a share is >= .5 with a .2 lead over the next language in that layout.
- Refuted if none, with >= 8 solvable languages.
- Otherwise undecided.
Arabic is reported but not decided on (T351's known artifact, as in T423). Timm is a false-alarm check under
the same candidate test.

## Abstaining
No verdict on the Voynich without the passing control. A language with an unread control is not excluded.
