# T1468: recount of T419d, plan written before any count

Sources read: results/t419d/t419d.md, task row T419, finding F460, issue #1071, and only the
docstring of scripts/t419d_length_budget.py (the report does not state the rule fully).

## What is counted

- 24 rows: tokens, raw r, Delta, z for M1 (body length vs closing-unit length, stratum page and
  body's last glyph) and M2 (run length vs frame length, stratum page and the glyphs on each side
  of the run), in A and B, for ZL, IT2a, Latin, Italian and German.
- 12 control rows: planted budget and shuffle-only Delta and z, pass flags.
- Calls and verdicts from the docstring rule.
- F460's ranges, and its exploratory T419d2 values (word start also held fixed) and i-run means.

## Parse steps of the blind pass (natural readings, to be checked against the code later)

1. ZL3b-n.txt and IT2a-n.txt; paragraph loci (type P) only; language from the page's $L.
2. Drop <...> comments; <-> and <~> and "." and "," end a word; [a:b] takes a; letters inside
   {...} kept; a word with ? or a character outside a-z is dropped.
3. Glyph units: cth, ckh, cph, cfh, ch, sh, else one letter.
4. Closing unit: final glyph in y n r l m s o; for n r l m s it also takes the i-run before it and
   one a or o before that. Body = the rest, not empty.
5. e-run or i-run: the longest run (first on a tie) in a word holding one; frame = other units.
6. Natural text: the Bible XML of each language, letters only, diacritics stripped, poured from
   the start into the Voynich cell's lines, word for word. M1 closing unit = last vowel group
   (aeiouy) plus what follows. M2 letter = the most often doubled one.
7. Delta = r - mean r over 200 shuffles; z = Delta / sd of the shuffled r.
8. Planted budget and shuffle-only as the docstring states, one seeded draw each.

## Tolerances

- Tokens, raw r, i-run means, calls, pass flags and verdicts: exact to the last printed digit.
- Draw-based: |T419 - recount| <= 4 * SE_diff + half the last printed digit,
  SE_diff = sqrt(SE_target^2 + SE_own^2), SE_target = SE_own * sqrt(own draws / target draws).
  The draw count is the one T419's code ran (200 assumed until it is read).
  - shuffle Delta: SE_own = s / sqrt(n), s the sd of the shuffled r.
  - z: SE_own = sqrt(1/n + z^2 / (2(n-1))).
  - control Delta and z come from one control data set, so its own draw adds spread:
    v = sd of the control set's raw r over 50 control draws. Delta: SE_own = sqrt(v^2 + s^2/n).
    z: SE_own = sqrt((v/s)^2 + 1/n + z^2/(2(n-1))).
- A range end in F460 takes the tolerance of the row that gives that end.
- No p value or share is reported, so the pooled rule does not arise.

## Deciding rows

Deciding: every value of t419d.md (both tables and the verdict line) and F460's T419d values
(M1 ranges, B i-minim Delta and z, planted 12 of 12, shuffle-only |z| <= 1.9).
Not deciding: F460's T419d2 values and i-run means.

## Decision rule (issue #1071)

supported if every deciding value matches and the control outcomes and calls follow; refuted if
one fails under the reviewed reading, with a concrete case; undecided if a check cannot run.
If the logged values need the loader that deletes {...} letters, judge under it and report the
kept-letters values beside them.
