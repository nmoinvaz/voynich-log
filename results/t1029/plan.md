# T1029 · Independent recount of T862's plume and loop disagreements

Written before any count. Inputs: results/t862/README.md, results/t862/plan.md and the T862 task row
(the rule on #465). No T862 script is read, imported or run before pass 1 is finished. Standard library only.

## Hypothesis

T862's reported counts follow from its stated rule when recomputed without its code:

| Quantity | Reported |
|---|---|
| Pages with sites (A+B / A / B) | 196 / 114 / 82 |
| Plume sites, disagreements (A+B) | 9,393, 42 |
| Loop sites, disagreements (A+B) | 9,218, 58 |
| A: plume sites, plume, loop sites, loop | 3,460, 24, 2,476, 14 |
| B: plume sites, plume, loop sites, loop | 5,933, 18, 6,742, 44 |
| Expected plume (A+B / A / B) | 49.77 / 21.24 / 28.53 |
| Upper p (A+B) | .955445 |
| No-comma pool: sites, disagreements, expected | 6,548 / 6,343 sites, 25 / 41, 33.19 |
| Coverage (pooled) | 4,024 keys; 1 no unique pair; 1,145 unequal; 2,878 equal; 23,499 words; 23,284 readable; 21,832 matching; 15,687 with a site |

## Rule (from the T862 plan)

1. Files: ZL3b-n and IT2a-n. Pages: ZL `$L=A` or `$L=B` in the page header, the ZL map used for both files.
2. Key: page and line number of a P-type locus. Keep keys that occur exactly once in each file.
3. Tokenize each line on `.` and `,`. Keep a key only when both files give the same token count; an
   unreadable token still counts as a token.
4. Pair tokens by position. Keep a pair only when both strings match `[a-z]+`.
5. Glyph units: cth, ckh, cph, cfh atomic and literal; ch and sh map to one family (plume); k and t to
   another (loop); every other character is literal.
6. Keep pairs whose whole mapped sequences are equal. Each plume or loop symbol in the mapped sequence is one
   site, repeats included. A site is a disagreement when the two original glyphs differ.
7. Per page: a = plume sites, b = loop sites, d = all disagreements. X(page) is hypergeometric:
   P(x) = C(a,x) C(b,d-x) / C(a+b,d). Pool by exact integer convolution. Expectation = sum d*a/(a+b).
   Upper p = P(X >= observed plume count), ties included, exact fractions.
8. Report pooled A+B, A alone, B alone, and the pool without lines where either file has a comma.

## Favors, refutes, decision

* Supported: pages, site counts, disagreement counts (both families, all four samples) match exactly and
  every expectation matches to 1 decimal under the deciding reading.
* Refuted: any one of these fails under the deciding reading. The report names a concrete case as file:line.
* Undecided: a check cannot run (missing data, or the plan cannot be applied).
* The strongest alternative is that the reported numbers came from a parse convention the plan does not
  state. That is why the unstated steps are listed and each is varied once on its own.
* Upper p is reported and compared to .955445 but is not a decision item; it follows from the counts.
* No Monte Carlo is used. Everything is exact.

## Unstated steps and passes

The plan leaves these open: which locus types count as P; handling of `<!...>` comments; `<%>` and `<$>`;
`<->` and `<~>` gaps; `[a:b]` choices; `{...}` markup and apostrophes; inline `@NNN;` codes; question marks;
case; the meaning of "equal token counts" after gap handling.

* Pass 1 (independent): my own literal conventions, fixed in `scripts/t1029_recount.py` (`PASS1`) before it runs.
  Descriptive only.
* Pass 2 (deciding): after pass 1, read the reviewed code only to find its convention for each open step
  above. Record each in the unstated-steps table in README.md. Recount with those conventions, written into
  the same script as `PASS2` before pass 2 runs. The verdict is judged on pass 2.
* Single-step variations are shown for each open step to say how far it moves the counts. They are exploratory.
* Anything decided after seeing a count is labeled exploratory.

## Controls

* Hand-built toy pair of files run through the recount: self-copy gives zero disagreements; a swap of the two
  files gives identical counts; a multi-site word and a bench-gallows word give the hand-computed answer.
* Convolution check: exhaustive enumeration of a two-page toy equals the convolution.
* If a control fails, report it and do not score the manuscript.
* Two full runs must be byte-identical.

## Output

`results/t1029/README.md` (verdict, unstated-steps table), `checks.csv` (every failing case as file:line),
`pages.csv`, `plan.md`. Report `~/out632/REPORT.md`.
