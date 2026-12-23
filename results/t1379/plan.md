# T1379: recount of T317 (Voynich rows)

Written before any count. Read so far: issue #982, results/t317.md, the task rows of T317 and T316, finding F320.

## What is counted

For Currier A and B separately, from ZL3b: pairs at lag 1 and lag 2, mutual information (bits, plug-in) of the two first glyphs at each lag, z1 and zd against 500 within-paragraph line shuffles.

## Parse (blind first pass)

1. File: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt. Language from the page header `$L=A` or `$L=B`.
2. Keep loci whose type is P (any subtype). A paragraph opens at `<%>` and closes at `<$>`; a new page also closes it.
3. Drop `<!...>` comments and other `<...>` tags (`<->` splits words). `[a:b]` takes the first reading. `{...}` keeps its letters; the deleted-letters loader is run beside it. `@nnn;` codes become `?`. Lower-case the text.
4. Words split on `.` and `,`. Glyphs: cth, ckh, cph, cfh, ch, sh are one glyph each, else one character. Characters outside a-z and `?` are removed. Empty words are dropped.
5. Drop each paragraph's first line, then lines with no word. A line whose first glyph is `?` stays in place but forms no pair.
6. A pair is lines i and i+lag of the same paragraph, lag 1 or 2, first glyphs different, and first words more than 2 edits apart (Levenshtein over glyphs).
7. MI over all kept ordered pairs (earlier glyph, later glyph) of one language at one lag.
8. Null: shuffle the kept lines within each paragraph, 500 draws, filters reapplied. z1 = (MI1 - mean) / sd. d = MI1 - MI2 on the same draw; zd = (d - mean d) / sd d. Population sd. Seed 1379.

## Tolerances

- Exact: pair counts (integers) and MI values, to the last printed digit.
- z1 and zd: 4 * sqrt(SE_target^2 + SE_own^2) + 0.005, with SE = sqrt(1/n + z^2/(2(n-1))), n = 500, z = own value, SE_target = SE_own (both 500 draws).

## Deciding rows

A and B: pairs at lag 1, pairs at lag 2, MI lag 1, MI lag 2, z1, zd (12 values, from t317.md; F320 repeats them), and the call: supported if zd >= 3.0 in A or B, the controls being taken as printed (pass).

## Decision

supported if every deciding value matches and the call follows. refuted if one fails under the judged reading, with the concrete case. undecided if a check cannot run. Steps unstated in T317 or T316 follow the reviewed code's convention once the blind counts are committed; each is listed in unstated.csv. If the logged values need the loader as it ran when logged, it is used and the committed loader's values are reported beside them.

## Out of scope

Planted acrostic and local-style rows: taken as printed.
