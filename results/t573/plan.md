# T573 plan: where does the cipher put y, n and r inside words?

Issue #189. Written before any T573 number was computed. Descriptive; the rule gives no verdict.

## Question (the scribe's process)

T568 found that after `y` a space follows 77% of the time in T535's B texts against 91% in Voynich B. A scribe working
from a table writes each spelling as it stands, then leaves a space when the spelling is done. If a table spelling
ends in `y` and the same scribe sometimes runs two spellings together (T541, T544), a `y` lands mid-word. The
hypothesis: T535's spellings or joins put `y`, `n` and `r` inside words where the Voynich keeps them at word ends.

## Inputs (nothing generated, nothing downloaded)

- T535 B verdict texts `results/t535/B_seed610..614.lines.jsonl`, loaded with `t568_h2_parts.load_t535` (glyph tokens
  joined into characters, as T568).
- Voynich B: `mx.setup` + `SC.structure("B")`, `N.chars(N.flat(...))`, as T568. For the split classifier the words are
  `SC.words(U.V["B"])`, as T544.
- Words are space-separated tokens; a word is a tuple of characters. Length is its character count.

## Measures

1. For each of y, n, r, l, m and each word length 2 to 8: of the glyph's occurrences inside words of that length
   (each position counts once), the share that sit at the last position. Final plus non-final equals the total, so the
   counts are listed. T535: each of five texts, plus their median. Voynich B once.
2. The 20 commonest word forms (types) with a non-final y, in each text, with counts. Pooled T535 is also given.
3. Split share: of those non-final-y forms, the share that splits into two common words, by T544's classifier,
   against the share that does not (single spellings). Reported over types and over tokens.

## T544's split classifier

T544 measures the split share as `C.joins(SC.words(...))[1]`, `C` being `t531_combined`, which imports `joins` from
`t252_joins.py`. `joins(ws)`: common = word types seen at least 5 times; hapax = types seen once; a hapax is split if
some cut w[:i], w[i:] has both parts common. The share is split hapaxes over hapaxes. Applied unchanged to each text,
it gives the share for all hapaxes. For non-final-y forms (mostly not hapaxes) the same predicate, `any(w[:i] in common
and w[i:] in common)`, with `common` taken from the whole text, is applied form by form. That predicate is the body of
`joins`, but not its hapax filter, so it is labeled "T252 predicate" and the share among hapax forms with a non-final y
is also given, which `joins` itself would give. The forms are classed run-together or single by this predicate only;
no other split test is added. A form that is itself common (count of 5 or more) is split by the predicate if it
decomposes, so common forms such as `ydaiin` can be called joins; this is flagged, not corrected.

## Controls (run first, kept whether they pass or not)

1. Per glyph and text: final + non-final occurrences = total occurrences, and the total equals the count of that glyph
   in the flat character stream and `t568_h2_parts.parts()` count.
2. After-y space share: T535 median 77% and Voynich 91% (T568 `parts()['y']['next']`), reproduced to the rounded percent
   from the counts here (final y over all y), and equal to the T568 value to 1e-9.
3. `joins()` on Voynich B reproduces T544's stored `voynich.B.split` (0.41189...) to 1e-9. T535 B text share is
   recorded beside it.
4. Shuffled control (exploratory label): none; the measure is a count.

If a control fails, report it and do not score Voynich.

## Decision rule

None. Descriptive only. The report states the shares and forms; no verdict is attached. Anything added after seeing
results (for instance a per-glyph breakdown of what follows a non-final y) is labeled exploratory.

## Can the evidence go both ways?

Yes in the sense that the counts could show T535's non-final `y` forms to be mostly joins, mostly single spellings, or
a mix; but with no decision rule the outcome is a description, not a test.
