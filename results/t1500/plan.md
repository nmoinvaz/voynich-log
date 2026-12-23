# T1500 plan: recount of T207

Written before any count. Read so far: issue #1103, T207's row, F358, the T207 section of
results/t207_208.md and the docstring of scripts/t206_208.py (the report and row do not state
the rule fully). No code of T207 and none of its imports has been read or run.

## What is counted

For four texts (Latin Bible, Timm's generated text, Voynich A, Voynich B):

- page turns: the last paragraph of page i against the first paragraph of page i+1, both with 20
  words or more;
- observed exact count: sum over turns of word types present in both paragraphs;
- observed variant count: sum over turns of types of the second paragraph that are not in the
  first but are one edit (substitution, insertion, deletion) from a type of the first;
- null: 200 draws; each draw replaces every turn's second paragraph with the first paragraph (20
  words or more) of a random same-stratum page that is not adjacent to page i;
- excess = observed / null mean - 1; z = (observed - null mean) / null standard deviation;
- reading: copying if variant z >= 3 and variant excess >= exact excess; topical if exact z >= 3
  and variant excess < half the exact excess; else unclear;
- control gate: Latin must read topical and Timm copying, else control-failed.

## Parse steps of the blind pass

These are my own readings of steps the rule leaves open.

- Voynich: dl/ivtff/ZL3b-n.txt. Page = IVTFF page header, in file order. Only P loci. A paragraph
  ends at `<$>` or at the page end. Remove `<...>` tags; `[a:b]` takes a; `{xy}` keeps xy. Words
  split at `.` and `,`. A word with `?`, `@` or any other non-letter is dropped.
- Voynich A and B: page variable `$L`; a turn needs both pages in the language. Stratum = (`$I`,
  `$H`) of page i+1.
- Latin: dl/bible/Latin.xml. Page = chapter, paragraph = verse, stratum = book. Words are
  lowercased letter runs.
- Timm: page = 29 lines (the file's `text.lines_per_page`), comment and blank lines dropped. A
  paragraph starts at a page start and at a line beginning with p or f. One stratum.
- Random seed 1500, null standard deviation with n - 1.

Where the reviewed code differs, its convention is judged and the step goes in unstated.csv. If
the logged values need the loader as it ran when logged (letters inside `{...}` deleted), that
loader is judged and the committed loader's values are reported beside it.

## Tolerances

- Turn counts and observed exact and variant counts: exact.
- Readings, the control gate and the verdict word: same label. A control gate or reading that one
  draw decides is judged by the draw tolerance on the value behind it.
- Draw-based values: |T207 - recount| <= 4 sqrt(SE_target^2 + SE_own^2) + half the last printed
  digit. SE is computed from my null mean m, standard deviation s and observed count o, with n the
  draw count of each side (200 for mine; T207's as its code actually ran, 200 until read):
  - null mean: s / sqrt(n)
  - excess: o s / (m^2 sqrt(n))
  - z: sqrt((1 + z^2 / 2) / n)
- No p or share is logged by T207, so the pooled-share rule does not apply.
- A value that depends on set or dict order is run with PYTHONHASHSEED 0 to 4, reported as a
  spread and judged by it.

## Deciding rows

All rows of checks.csv marked deciding: the 4 turn counts, 8 observed counts, 8 null means, 8
excesses, 8 z values (from the report table; F358's rounded copies are listed and judged too),
the 4 readings and the control gate.

## Decision rule

supported if every deciding value matches and the control outcomes and the call follow; refuted
if one fails, with a concrete case; undecided if a check cannot run.
