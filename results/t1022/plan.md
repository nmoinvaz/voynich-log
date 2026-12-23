# T1022 · Recount of T1007

Frozen for [#625](https://github.com/nmoinvaz/voynich-log/issues/625) before any count.
Claim: T1007's per-reading counts follow from its stated rule.

## Sources

Rule: `results/t1007/plan.md`, `README.md` and #610. Data: ZL3b-n and IT2a-n in
`dl/ivtff`. No T1007 or T442 script, cell table or coverage file is opened before the
first pass is pushed. Handover notes from earlier recounts carry some parse habits
(drop `'` with braces, strip padding after the locus), so those are not blind.

## First-pass reading

- Page header `<fNN..>`; keep `f[0-9]+[rv]` except f101r and f101v.
- P record: locus whose type letter is P. File order. Keep pages with n >= 8, empty records included.
- k = floor(n/4). First k are top, last k bottom, both outer. The rest are middle.
- Text: drop `<!...>` comments and all `<...>` tags; `[a:b]` keeps a; drop `{`, `}`, `'`.
- Split on `.`, `,`, `<->`, `<~>` and blanks. `@nnn;` is one unit; every other character is one.
- Nonempty: length > 0. Flag: any unit is `?`. End bit: raw record holds `<$>`.
- Stratum: page, (length-1)//10, end bit. Informative: a > 0, b > 0, 0 < d < a+b.

## Statistics

X is the outer flags in informative cells. E is the sum of a·d/(a+b). p is the inclusive
upper tail of the convolved hypergeometrics. All in integers and fractions; round once for output.

## Checks and verdict

Per reading: informative pages, cells, marked lines, X, E (2 decimals), p (4 decimals),
full and informative pages and cells, and the top, middle, bottom and all counts.
Extra, outside the verdict: cutoffs 33 and 23, and the two pilot SHA-256 digests.

- supported: pages, cells and counts exact, E to 2 decimals, p to 4.
- refuted: one fails under the reviewed code's convention, with a file:line case.
- undecided: a check cannot run.

Where a number differs after the first pass, or a step is unstated, adopt the reviewed
code's convention and list it as fitted in the unstated-steps table.
