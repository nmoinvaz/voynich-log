# T1012 · independent recount of T950

Frozen for [#615](https://github.com/nmoinvaz/voynich-log/issues/615) before any check.

## Sources read before this plan

The T950 README, the rule on #553 and `results/t950/plan.md`, which the README links.
No T950 or T442 script and no T950 CSV. The recount script imports neither.

## Parse defaults

| Step | Default | Stated in |
|---|---|---|
| Records | lines `<page.number,code> text`; `#` lines and page headers skipped | IVTFF |
| P loci | code whose type letter, after the position mark, is `P`; every subtype | rule |
| Page pattern | `f` + digits + `r` or `v` + optional digits; fRos is out | unstated ("numeric") |
| Key | (page, line number); a duplicate stops the run | plan |
| Comments and tags | `<!...>`, `<%>`, `<$>`, `<@...>` removed | plan |
| Token breaks | `.`, `,`, `<->`, `<~>`; empty tokens dropped | plan (`<~>` as second drawing gap) |
| Alternatives | `[a:b]` takes `a` | plan |
| Braces | `{` and `}` removed, contents kept | plan |
| High codes, `'`, other marks | kept, so the stream is nonplain | unstated |
| Plain | joined tokens fully match `[a-zA-Z]+`, then lowercased | rule |
| Cuts | set of cumulative token lengths without the end | plan |
| Token count | nonempty tokens before any `?` is deleted | unstated |

## Checks, each exact

| Count | T950 |
|---|---:|
| Shared P keys | 4,118 |
| Unmatched keys / empty streams | 0 / 0 |
| Plain pairs | 4,051 |
| Coverage, two decimals in percent | 98.37 |
| Plain letter differences | 0 |
| Plain equal letters with moved cuts | 0 |
| Plain pairs with unequal token counts | 0 |
| Matching with each `?` as exactly one letter | 0 |
| Matching only with `?` deleted, equal / unequal token counts | 62 / 5 |
| Unresolved | 0 |
| `?` marks on those 67 lines | 129 |
| Lines where length difference equals the mark count | 67 |
| Unequal-count lines where IT2a has exactly one more token | 5 |

The one-letter test is the anchored regex with `?` as `[a-z]`. The optional test uses `[a-z]?`.
"Only with deletions" means the optional test passes and the one-letter test fails.
"Matching only after deleting ?" also requires that dropping every `?` gives VT0e's letters.

## Verdict

- supported: every count reproduces
- refuted: one fails under the reviewed code's conventions, with a concrete case
- undecided: a check cannot run

## Order

1. Commit this plan.
2. Run the recount on these defaults and commit it.
3. Read the T950 and T442 code. Adopt its convention on each unstated step, and list any that differ.
4. Sweep the alternative readings, then run twice and compare bytes.

Controls: toy fixtures for each parse step, and a dropped letter in one real VT0e line must fail.
