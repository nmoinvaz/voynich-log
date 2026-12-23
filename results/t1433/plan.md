# T1433 plan: recount of T059's line-edge word forms

Written before any count. Sources read: issue #1036, `results/t059.md`, T059's row in `tasks.csv`, F072, and the header of `ZL3b-n.txt`.

## What is counted

For Currier A and Currier B in ZL3b:

- the multisets of line-initial, line-final and mid-line words;
- the 20 commonest types at each edge;
- for each, the edge rate (edge count / edge words) and mid-line rate (mid count / mid words);
- the number of the 20 with mid-line rate < 0.2 x edge rate;
- the six commonest edge types with counts, and the rare types in rank order (first eight).

## Parse (blind pass)

1. Input `dl/ivtff/ZL3b-n.txt`. A page's Currier language is `$L` in its page header.
2. A line is one locus line whose locus type starts with `P` (paragraph text). Labels, circular and radial text are left out.
3. Remove `<!...>` comments and all other `<...>` marks. `<->` and `<~>` become a space.
4. `[x:y]` takes the first reading `x`. Braces are removed and their letters kept. `@NNN;` becomes `?`.
5. Words split on `.`, `,` and spaces. Words are lowercased and apostrophes dropped; empty pieces are discarded. A word holding any character outside `a-z` (such as `?`) keeps its place at the edge or middle but is not counted.
6. Lines with at least two words count. Initial = first word, final = last word, mid = the rest.
7. Ties in the top 20 keep order of first appearance.

A second blind variant deletes `{...}` with its letters, as the issue names that loader.

## Tolerances

F072 and the report print no shuffle value or p, so every value is exact: tolerance 0, lists equal in members and order. The issue's standard-error rule has no row to apply to.

## Deciding rows

- the four rare shares (A and B, initial and final);
- the six top types and counts in each of those four cells;
- the four edge-only example lists of the report;
- F072: each of saiin, sain, sol, sar, sor is a rare B line-initial type in the top 20; each of am, dam, otam, qokam, okam is a rare B line-final type in the top 20.

Timm and the 8-word-cut rows are out of scope and taken as printed. The S146 cross-reference is not a value of this task and is not checked.

## Decision

- Supported: every deciding value matches and the call (A and B edges hold rare types; B starts with s-words) follows.
- Refuted: a deciding value fails under the reviewed code's convention for unstated steps, with a concrete case.
- Undecided: a check cannot run.

If the logged values need the loader as it ran when the task was logged, they are judged under it and the committed loader's values are reported beside them.
