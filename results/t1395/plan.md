# T1395 plan: recount of T157

Written before any count. Sources read: issue #998, the T157 section of
results/t156_161.md, T157's row in tasks.csv, finding F159.

## What is counted

For Currier A and B in ZL3b: the share of paragraph-first words that split into
two parts of 2 glyphs or more, both found in the vocabulary, against mid-line
words matched one-to-one by glyph length over 200 draws. The Latin joined-word
control is out of scope and taken as printed. Nothing is read or decoded.

## Parse, blind pass (most natural reading of each unstated step)

1. File ZL3b-n.txt. Language is `$L` in the page header; pages without A or B are left out.
2. Lines are loci whose type is P (any subtype). A paragraph starts at a line holding `<%>`.
3. `[x:y]` takes x. `{...}` keeps its letters (second mode `deleted`: brace and letters removed,
   the loader as it ran when logged). Inline `<...>` comments become a word break if `<->`,
   else are removed.
4. Words split at `.` and `,` and white space. A word with any character outside a-z is dropped.
5. Glyphs: cth, ckh, cph, cfh, ch, sh are one glyph each; every other letter is one.
6. Paragraph-first word: first kept word of a paragraph's first line.
7. Mid-line word: any kept word of a P line that is neither first nor last on the line.
8. Vocabulary: every kept word of the P lines of the same language.
9. Splittable: some cut gives two parts, each 2 glyphs or more, both in the vocabulary.
   All paragraph-first words count in the denominator, short ones too.
10. Draws: 200. Each draw picks, for every paragraph-first word, one mid-line word of the
    same language and glyph length, uniformly, with replacement. A word with no length
    partner contributes none. Seed `random.Random(1)`.
11. Draws beaten: share of draws whose splittable share is strictly below the title share.

## Tolerances

| Value | T157 | Tolerance |
|---|---|---|
| Title words A, B | 203, 443 | exact |
| Splittable A | 50.7% (0.5073891625615764) | exact to the printed digit |
| Splittable B | 51.2% (0.5124153498871332) | exact to the printed digit |
| Matched mean A, B | 63.0%, 77.2% | 4*sqrt(SE_target^2+SE_own^2)+0.05 points; SE_own = sd of the draw shares/sqrt(200), SE_target = SE_own |
| Draws beaten A, B | 0.0%, 0.0% | 4*sqrt(2)*SE+0.05 points; if 0 or 1 in either run, SE = sqrt(pbar(1-pbar)/200), pbar = (hits_target+hits_own+1)/402; else SE = sqrt(p(1-p)/200) of own p |

F159's later values (A 46.7% against 61.8%, B 50.6% against 77.1%, T785) belong to the loader
that keeps rare-glyph words. They are compared under the committed loader and do not decide.

## Deciding rows and rule

Deciding: title words, splittable share, matched mean and draws beaten, for A and B (8 rows),
and the call: fused-like only if the title share beats 99% of draws or more, so `refuted` if not.

The recount's verdict is `supported` if every deciding value matches and the call follows,
`refuted` if one fails under the reviewed code's convention (given with a concrete case), and
`undecided` if a check cannot run. Unstated steps are first taken as above; after the blind
counts are pushed, T157's code is read and its convention is used.
