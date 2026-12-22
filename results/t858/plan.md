# T858 plan

Written before any count. Independent review of T842 (results/t842/plan.md, README.md, score.json,
gate.json). T842's code was read only for set iteration and the edit-distance filter, as the task allows;
nothing is imported from it. Data: dl/ivtff/ZL3b-n.txt and IT2a-n.txt, sha256 checked against score.json.

## Hypothesis

T842's X (1,667 ZL, 1,594 IT2a), its once-only word counts, movable counts and cells follow from its
stated rule when recounted from the rule alone.

## What would favor it over the strongest alternative

The strongest alternative is that the counts depend on an unstated choice in the code (tokenizer, which
lines count, what a word with an unreadable glyph does, pair distance, split test). Every number matching
exactly after a first, rule-only implementation favors "follows from the rule". A mismatch that moves
only after I change a choice the plan does not fix shows the rule is under-specified, not wrong.

## What would refute it

Any compared number that differs, with a concrete case (word, line, file:line) that I can name.

## Rule as I read it (first implementation, fixed now)

1. Reading: file; B = pages whose `<fNN>` header has `$L=B`. Paragraph locus = locus tag whose type is
   `P` (second char of the code after the comma: `+P`, `@P`, `=P`, `*P`). Labels, ring and other loci out.
2. Text of a locus: drop `<...>` tags (comments, `<%>`, `<$>`), `<->` is a drawing gap that splits nothing
   for slot counting; `[a:b]` takes a; `{}` and `'` removed; words split on `.`, `,` and space. Empty
   result of `[:b]` is an unreadable word. Lines with no words are skipped everywhere.
3. Glyph units: `@NNN;`, `c`+`t|k|p|f`+`h`, `ch`, `sh`, otherwise one character. Plan fill 1 says T806's
   units; I use the EVA ones above from the file's own convention and report any word where T806's would
   differ only if a count mismatches.
4. Types: counted over every paragraph locus of the reading (all pages, all languages A and B). Once-only
   = type count 1. A word with `?` in it is a type, takes no slot, but keeps its place in the line.
5. Position k of a word = index in the written line (0-based, `?` words included). Slot: first (k=0),
   last (k=len-1), middle otherwise; a one-word line is first.
6. X = unordered pairs of slotted once-only words on one B line, k differing by 2 or more, Levenshtein
   distance (insert, delete, substitute; units) of 2 or more. Xu = those pairs where neither word splits
   cleanly (some cut at a unit boundary leaves two types each counted 5 or more). X1 = pairs at distance 1.
7. Cell of a slot = (page, third = 3n//N for line n of N lines with words on that page, paragraph-first
   line (`<%>`), last line (`<$>`), slot, length = units clipped to 2..8).
8. Movable once-only word = once-only word whose cell holds at least one word that is not once-only.

## Checks

| id | check | against |
|---|---|---|
| C0 | file sha256 | score.json input |
| C1 | B word count per reading | gate.json words |
| C2 | once-only words | gate.json once |
| C3 | movable once-only words | gate.json |
| C4 | unsplit once-only words (F252 split subset: once minus unsplit) | gate.json once unsplit |
| C5 | X | score.json main |
| C6 | Xu | score.json main |
| C7 | X1 | score.json main |
| C8 | cell partition: exact expectation of X, Xu, X1 under within-cell exchange, from my cells | score.json E, Eu, E1; pass if within 3 SE of 999 shuffles (SD/sqrt 999) |
| C9 | R = X/E - 1 with my exact E | score.json R; stated verdict inputs (R, p) not re-derived beyond a 999-shuffle run of my own |
| C10 | edit-distance filter: second method (DP on all pairs vs length-bucketed prefix/suffix test) | agree |
| C11 | count cells and report; score.json has no cell counts, so only C8 tests the partition | info |

Cell counts are not in any T842 output. C8 is the only route to test them and is a statistical, not exact,
comparison. If C8 passes and C1-C7 match exactly the verdict is supported; any exact mismatch refutes with
the case; if a check cannot run it is undecided.

Run: nice -n 10, one process, under 10 minutes. Any choice made after seeing a mismatch is exploratory.
