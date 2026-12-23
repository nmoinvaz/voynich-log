# T1401: recount of T179, plan

Written before any count. Sources read: the T179 section of results/t177_183.md, T179's row in
tasks.csv, finding F181 and issue #1004. Also seen, incidentally: the first table (T177) at the top of
the same report, and README.md's download and round notes. No T179 script was opened.

## What is counted

For each of Voynich A, Voynich B, Latin, Italian, Greek, over the first 10,000 tokens:

- types with 2 tokens or more (count);
- the share of those types that have another type one edit away (percent, one decimal).

One edit is one substitution, insertion or deletion of one unit. The neighbor may be any other type in
the same 10,000 tokens, including a type seen once. The Timm and Naibbe rows are taken as printed.

## Parse steps (blind pass)

Voynich, dl/ivtff/ZL3b-n.txt:

1. A page's language is `$L=A` or `$L=B` in its header line. Pages without `$L` are skipped.
2. All loci of that language in file order, labels included.
3. Remove `<!...>` comments. Every other `<...>` tag becomes a space.
4. `[x:y]` becomes its first reading `x`.
5. Braces, two loaders: `kept` removes the braces and keeps the letters (current); `deleted` removes
   `{...}` with its letters (as before T796).
6. Split on `.`, `,` and white space. Keep only tokens made wholly of a-z. Others (`?`, `@nnn;`,
   capitals, apostrophes) are dropped.
7. Units: `cth ckh cph cfh ch sh` are one glyph each (longest first), every other letter one glyph.

Latin and Italian: dl/bible/Latin.xml and Italian.xml, the text of the `<seg>` elements in file order.
Greek: dl/dioscorides/dioscorides.xml, the text of `<body>` without `<note>` elements.
All three: lower case, NFC, a token is a maximal run of letters and combining marks. Accents are kept.
Units are characters. The choice of the Latin and Italian files is this plan's reading; the report names
only the language.

## Tolerances

Every value is an exact count or a share and must match to its last printed digit. Type counts match
exactly. Shares match when the recount, rounded to one decimal, equals the printed value. No value here
is draw-based, so no standard-error tolerance applies.

## Deciding rows

- The five type counts and five shares of the report table for A, B, Latin, Italian and Greek.
- The call for A and for B: generator-like when a generator (printed 97.3, 99.2) is within 5 points of the
  Voynich share and every language share is at least 10 points below it.

F181's shares repeat the report's and are listed, not counted twice. "About 60% in real languages" is
not deciding.

## Unstated steps

Where T179's plan leaves a step unstated, the reviewed code's convention is read after the blind counts
are committed, listed in unstated.csv with its effect, and used to judge. If the logged values need the
`deleted` loader, they are judged under it and the `kept` values are reported beside them.

## Decision

- supported: every deciding value matches and the call follows.
- refuted: a deciding value fails under the reviewed reading, with a concrete case.
- undecided: a check cannot run.
