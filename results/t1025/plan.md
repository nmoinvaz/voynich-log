# T1025 plan: independent recount of T880 (#628)

Written before any check. Read so far: #628, #483, results/t880/README.md and plan.md, results/t442/plan.md,
t442b_map.md, sources.md and t442b_tables.json (the tables the T880 plan names). No T880 or T442 script or CSV.

## Order

1. Push this plan.
2. Blind pass: own reader and counts with the choices below. Commit and push it, whatever it gives.
3. Read the T880 and T442 code. Adopt its convention for each step the plans leave unstated, list each in the
   unstated-steps table with the blind choice and its effect, and rerun. The verdict is judged on that run.

## Blind choices for unstated steps

- P lines: every locus whose type starts with P, keyed by (page, locus number) from the locus tag.
- Markup: `<!..>`, `<%>`, `<$>` and other tags removed; `<->`, `<~>`, `.` and `,` end a word; empty words dropped.
- `[a:b]` takes the first reading; braces are dropped and their content kept; `@nnn;`, `?` and `'` stay, so the
  word is unreadable.
- FG and CD: split native words into table units, longest first; a unit unmapped or mapped to `?` makes the
  word unreadable. Then lowercase.
- Readable word: `[a-z]+`. An unreadable ZL or IT2a slot is neither an agreement nor a dispute.
- Older line: missing key, then word count differing from ZL and IT2a, then word equal to neither candidate.
  Ties are removed first.
- T409 glyphs: `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh` are one glyph each, every other letter one.

## Checks

Decision checks, against the issue and the T880 README:

| Check | FG2a | CD2a |
|---|---|---|
| All sites: common matches / sites | 402 / 661 | 195 / 298 |
| All sites: expected share, 1 decimal of a percent | 54.9 | 56.5 |
| Equal length: matches / sites | 232 / 373 | 120 / 194 |
| Equal length: expected share, 1 decimal | 57.3 | 53.2 |

Reported beside, not deciding: the reference-unit and exclusion tables, T442b's pooled side rows, page and
variable-page counts, X and its expectation, the exact upper p, the two margin SHA-256 digests, and the exact
cutoff, false-call rate and power. The 200-draw call counts depend on the sampler and are tried only after the
code is read.

## Verdict

supported if every decision check matches; refuted if one fails under the reviewed code's conventions, with a
concrete case (file and line); undecided if a check cannot run.

## Method

- Exact integers and fractions for expectations and tails; no floating comparison in a verdict.
- Controls: the hypergeometric convolution against exhaustive assignment on a toy, and a run without page
  removal, which must not reproduce the sites.
- Python 3.10 standard library, `-I -B`, one process at below-normal priority; two runs byte-identical.
