# T480 step 1: is there a base/mark glyph pair, as in an abugida?

Fixed before any scoring. Issue #96 and its redesign comment. Step 2 (a solver) is out of scope.

## Scribe model

He has a table with one sign per consonant, one small mark per vowel except a, and one full sign per
vowel. For each syllable he writes the consonant sign, then the vowel mark if the vowel is not a. A
vowel with no consonant before it gets its full sign. A mark therefore always follows a consonant sign.

## Earlier work

- T016 (F016): Sukhotin on EVA finds o a y e n vowel-like. Exploratory.
- T391 (F402): that split places inside words as a natural alphabet's vowels do. Code reused:
  `t391_vowel_placement.sukhotin`.
- T392, T394 (F408, F412, F413): vowel/consonant patterns do not survive homophones; vowels one glyph
  each with merged consonants cannot reach the Voynich's entropy.
- T470 (F563): the solver cannot search 42 symbols, so this step is structural only.

## Encoding rule (positive control)

Latin and Italian Bibles, the first 60,000 words (`vx.bible`). Lower case, accents stripped, a-z only.
Vowels are a e i o u y; every other letter is a consonant. Left to right:

- consonant followed by a vowel: consonant sign, then the vowel's mark (no mark for a);
- consonant not followed by a vowel: the bare consonant sign (no virama, no conjuncts);
- any other vowel (word start or hiatus): the independent vowel sign.

Signs are relabelled with arbitrary integers (seed 480).

## Classes

Symbols under 0.2% of tokens are left out of the mark class (as Sukhotin does). An admissible mark
class has 3 to 12 symbols holding 20% to 50% of all symbol tokens; the rest is the base class.

Shares are over all mark-class tokens:

- MM: the token directly follows a mark in the same word;
- initial: the token starts a word.

Two splits, each the exact minimum over every admissible class (branch and bound; ties go to the
larger token share):

- S1: minimizes MM (the issue's transition test).
- S2: minimizes MM + initial, that is, tokens not directly after a base ("occurs only after a base").

Sukhotin's split is reported beside them and decides nothing.

## Controls

- Positive: S1 and S2 must each find a mark class with >= 90% of its tokens true marks, in Latin and
  in Italian. Otherwise: control-failed, and the Voynich is not scored.
- Negative (descriptive): the same Bibles as plain letters. If the Voynich were favored but plain
  letters pass the same bar, the result is not specific and is reported as undecided.

## Decision rule

The control's MM share is 0 by construction, so "2x" and "5x the control's" are both 0 and the issue's
rule cannot separate them. Fixed here instead: c = max(control MM share, 1%). The 1% stands for slips
of pen or transcription. Favored line 2c = 2%, refuted line 5c = 5%.

- Favored: S2 has MM <= 2c and initial <= 2c, in both A and B.
- Refuted: S1, the lowest MM any admissible class reaches, has MM >= 5c in both A and B.
- Otherwise undecided.

The literal rule (control share unfloored) is reported too.

## Voynich

ZL3b paragraph text, `t130_133.zl_lines`, Currier A and B, glyph tokens ch sh cth ckh cph cfh and
single EVA letters. Descriptive only: the same splits on IT2a, and with runs of e and of i joined into
one glyph.

## Descriptive

Does a mark start a word, in the control (true and found classes) and in the Voynich.

## Abstaining

Control failure gives no verdict on the Voynich. A failure says the blind test cannot find marks, not
that the hypothesis is false. No result here reads anything or names a language.
