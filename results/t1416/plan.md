# T1416 plan: recount of T079 and T080 (issue #1019)

Written before any count.

## Inputs

`dl/ivtff/ZL3b-n.txt`. Timm and language rows are taken as printed.

## Parse (blind reading)

1. A page header `<fN> <! ... $L=X ...>` sets the language. Only A and B are used.
2. Lines are the loci whose type code contains `P` (paragraph text). One locus is one line.
3. Remove `<->` as a word break, then every other `<...>` markup.
4. `[x:y]` takes the first reading. Braces are removed and their letters kept.
5. Lowercase. Split words at `.`, `,`, `<->` and whitespace.
6. A word with any character outside a-z (`?`, `@NNN;`, apostrophe) is dropped.
   Its neighbors become adjacent.
7. Length counts glyph units: `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh` are one each,
   every other letter is one.

The second loader variant deletes `{...}` with its letters. It judges only if the
logged values reproduce with it and not with step 4.

## Measures

- Raw: Pearson r over all adjacent word pairs, pooled across lines, per language.
- Excess: raw minus the mean r of 20 within-line shuffles (`random.Random(1416)`).
- Near removed: drop pairs within Levenshtein distance 2 on glyph units, both in the
  observed order and in each shuffle, then take observed minus shuffle mean.

## Deciding rows

| Row | Target | Kind | Tolerance |
|---|---:|---|---|
| raw A | +0.112 | exact | matches at 3 decimals |
| raw B | +0.139 | exact | matches at 3 decimals |
| excess A | +0.054 | draw | T |
| excess B | +0.082 | draw | T |
| near removed A | +0.048 | draw | T |
| near removed B | +0.073 | draw | T |
| T079 calls A, B: not language-like, not generator-like | | call | same call |
| T080 local: excess after removal >= +0.05 in A and in B (A no, B yes, undecided) | | call | same call |

T = 4 sqrt(SE_target^2 + SE_own^2) + 0.0005. SE_own = sd of the own shuffle r
values / sqrt(20). SE_target = SE_own sqrt(20 / n_target). n_target is the draw
count the reviewed code ran, 20 until that code is read.

The range -0.199 to +0.074 and Timm -0.008 are used as printed.

Text claims (F076, F077, e.g. "about half") are checked and reported, not deciding.

## Decision

supported: every deciding value matches and the calls follow. refuted: one fails,
with the concrete case. undecided: a check cannot run.
