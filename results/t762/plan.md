# T762 plan

Written before any logged statistic was recomputed with other words.

## Question

Do the logged numbers and verdicts of T413d, T418a, T418b and T418f change
when heads are read as written? T328's loader keeps only words made of
`a`–`z`. It drops words with a rare-glyph code, with `?` and with an
apostrophe.

## Method

The original scripts run unedited. Only `t328_gap_junction.lines` is
swapped, in memory. Paragraph splitting, measures, controls, seeds and
rules stay theirs.

## Readings

| Reading | Words kept |
|---|---|
| logged | as T328 |
| rare | also words with a rare-glyph code |
| **written** | every word, as T760's reader reads the first word. Primary |
| written-pf | as written, with ZL's ornate gallows codes counted as p/f |

- A head's numbers use its whole first line, so every word of every line is
  read the same way.
- A rare-glyph code, or a braced group holding one, is one glyph. It is not
  p or f, except in written-pf, which bounds the other choice.
- `?` is one glyph that is not p or f. An apostrophe is ignored.
- Controls pour Latin into the loaded lines, so their numbers move too.

## Order

1. Run the five scripts unpatched and compare with the logged files. Stop if
   any number differs.
2. Check that the swapped loader with the logged filter returns T328's lines.
3. Check that the first word of every `<%>` line matches T760's reader.
4. Run the other readings.

## Verdicts

A finding's verdict changes if the rule its script states gives another
answer under **written**. A rare or written-pf difference is reported beside
it.
