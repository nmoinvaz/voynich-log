# T1479: recount of T412d and T412d2

Written before any count. Sources read: the T412d, T412d2 and T412b reports, the T412 and
T1479 rows, finding F446, and the module docstrings (only) of the three target scripts, because
the reports do not state the switch definitions or the rule in full. No target code opened or run.

## What is counted

Switches in Voynich words and in natural letter pairs: frame share R, context excess
I(value; neighbor | frame), page excess I(value; page | frame), and the class by the rule.

## Parse

- ZL3b-n and IT2a-n from `dl/ivtff`. Paragraph loci (type P) only. Language from `$L`.
- Inline comments and markers removed; `<->` and `<~>` split words; `[x:y]` takes x;
  text inside `{...}` deleted (loader at logging time); `.` and `,` split words;
  a word with any character outside a-z (`?`, `@nnn;`) is dropped.
- Committed-loader variant (braces kept, letters inside them) reported beside it.
- Neighbor glyph: last EVA letter of the previous word, first of the next, within the line;
  a line boundary is its own category.
- Switches: e-run and i-run: words with exactly one maximal run, value = length (4+ pooled).
  k/t: exactly one of k t p f, it is k or t and not inside c?h. ch/sh: exactly one match of
  `ch|sh`. q: words starting `o` or `qo`, value q or not. a/o: exactly one `[ao]` directly
  before i l r m n s. l/r: last letter. d: words ending y, value whether d precedes it.
- Only frames with 10 or more tokens in the cell (transcription, language, switch).
- Natural: Bible XML (Latin, Italian, German), lowercase, accents stripped, letters only,
  poured in order into all ZL paragraph lines with the same words per line. Final pairs: the
  three pairs with the most frames of 10+ tokens holding each letter 2+ times. Inside pairs:
  the two such pairs among words with exactly one x or y before the last letter. Free plant:
  first Latin final pair, values shuffled within page.

## Measures

- R = (I(value; frame) - mean null) / H(value), 100 shuffles of values within page.
  Interval R +- 1.96 SD of R over 200 random halves of the pages, 5 shuffles each.
- Context and page: observed conditional MI minus the mean of 100 shuffles within frame;
  z = excess / SD of the null.
- T412d2: the same, shuffles within (frame, page); share = tokens in strata of 2 or more.
- Class: spelled if R >= .5; else context-set if either neighbor z >= 4; else free stroke if
  both z < 3; else unclear. Controls pass if each language has a final pair with R >= .5 or
  not, read context-set or spelled, with a neighbor z >= 4, and the plant reads free stroke.
  Map: same class in ZL and IT2a, else undecided.

## Tolerances

Half the last printed digit is h.

- Exact: tokens, values order, value shares (to h), movable share (to h), pair choice.
- Draw-based: |target - own| <= 4 * sqrt(SE_target^2 + SE_own^2) + h.
  - excess bits: SE = SD_null / sqrt(draws).
  - z: SE = sqrt((1 + z^2/2) / draws), z = own.
  - R: SE = SD_null / sqrt(draws) / H.
  - interval ends: SE = sqrt(SE_R^2 + (1.96 * SD_half / sqrt(2 * 199))^2).
  SE_target uses the draws the target ran (100 until its code is read).
- A class matches if equal, or if the quantity that decides it is within its tolerance of the
  threshold. Control gates likewise.

## Deciding rows and decision

Deciding: every number and class in T412d's two tables (natural and Voynich), the control
outcome, the readings-by-switch map, and F446's statements drawn from T412d.
Not deciding (checked and reported): T412d2 and F446's T412d2 statements.

supported: every deciding value matches and the control outcome and map follow.
refuted: a deciding value fails under the reviewed code's convention, with the case.
undecided: a check cannot run.
