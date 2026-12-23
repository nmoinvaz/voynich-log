# T1329 · Does an independent recount reproduce T661's three-line opening runs?

Written before any count. Python standard library only. Sources read before
this plan: results/t661/README.md and results/t661/plan.md, T661's task row,
F757. Not opened before the blind counts: results/t661/tables.md, T661's
scripts, logs, T658 and T643/T644 files.

Disclosure: a `grep F757 findings.csv` run before this plan also printed
the rows of F905, F921, F1199 and F1388 (reviews of T661's gates, not of its
manuscript counts). F1388 mentions fRos, "3,939 eligible openings" and a
GC2a alignment issue. None of it is used to pick a convention.

## Hypothesis
F757's manuscript values follow from T661's stated rule when recounted:

| Reading | Paragraphs | Order can change | Triple count can change | Observed triples | Exact mean |
|---|---:|---:|---:|---:|---:|
| ZL3b | 712 | 147 | 45 | 101 | 101.78 (README 101.7772) |
| IT2a | 746 | 143 | 43 | 100 | 99.61 (README 99.6131) |

and the call "pairs only" (exact upper-tail p above .05; README .641259 and
.513329; shuffle p .633837 and .517248). GC2a is out of scope.

## What favors it over the alternative
Alternative: T661's numbers depend on a loader or null convention that a
reader working from the stated rule would not reproduce (paragraph
boundaries, opening-glyph reading, class set, null definition). If an
independent reading of the stated rule gives the same exact counts and the
same exact null, the numbers follow from the rule. A mismatch that no
documented convention explains refutes. A step the report leaves open is
reported as a plan defect, not a failing check.

## Rebuild (own reading, fixed now; "blind pass")
1. Pages: ivtff page header `$L=A` or `$L=B` (A and B pooled). Other pages dropped.
2. Paragraph: lines from a line carrying `<%>` to the next line carrying `<$>`,
   locus type P only, never across a page.
3. Opening glyph of a line: strip `<...>` tags and `@NNN;` codes, take the first
   word (split on `.`, `,`, `-`), apply `[a:b]` first alternative, drop `{` `}` and `'`,
   then read the first glyph as one of cth ckh cph cfh ch sh or a single letter.
4. Twelve classes (T658's classes by T661's plan): q o d y s ch sh k t p f and
   other. ckh, cth, cph, cfh map to k, t, p, f. Everything else, including an
   unreadable opening (`?`), is `other`.
5. Seven pairs: y>o, y>d, o>q, d>q, s>q, q>ch, q>sh. A triple is three
   consecutive lines a,b,c with a>b and b>c both on the list. A quadruple is four
   consecutive lines with three listed edges. Overlaps count; no run crosses a
   paragraph.
6. Null: all class strings of a paragraph that keep its first two lines, its last
   line and its whole directed adjacent-pair table. Each string counted once
   (lines in a class are interchangeable, constant multiplicity). Exact
   distribution by dynamic programming over (remaining pair multiset, current
   class, previous class). Order can change when more than one string is legal;
   triple count can change when legal strings give more than one triple count.
7. Draws: 10,000 independent uniform draws, Random(1329), by T661's successor-list
   walk with rejection. Inclusive upper tail (k+1)/(N+1).
8. Exact p: P(X >= observed) from the exact distribution.

## Tolerances (fixed before any count)
| Row | Kind | Match rule |
|---|---|---|
| paragraphs, order can change, triple can change, observed triples (ZL, IT2a) | exact count | equal |
| exact null mean | exact | within 0.00005 of the README's 4 decimals; within 0.005 of F757's 2 |
| exact upper p | exact | within 0.0000005 of the README's 6 decimals |
| shuffle p (triples) | draws | 4 sqrt(SE_t^2+SE_o^2) + 0.0000005, SE = sqrt(p(1-p)/10000) for both (own draws = target draws) |
| four-line shuffle mean | draws | 4 sqrt(SE_t^2+SE_o^2) + 0.00005, SE = own SD/100 |
| four-line shuffle p | draws | as shuffle p |
| four-line observed count | exact | equal (non-deciding) |

Deciding rows: paragraphs, order can change, triple can change, observed
triples, exact mean, exact p, triple shuffle p, each in ZL3b and IT2a (16
values), plus the call: exact p above .05 and shuffle p above .05 in ZL3b
(IT2a descriptive, as in T661). Non-deciding: four-line rows, GC2a, my
controls, sampler diagnostics.
Verdict: supported if all 16 deciding values match and the call follows;
refuted if one fails under the adopted conventions, with a concrete case;
undecided if a check cannot run.

## Conventions
The blind pass above fixes my own reading. After the counts and a manifest
of their hashes are written (blind/), I read T661's scripts and loader to settle
every step the report leaves open. Those conventions are adopted in a second
pass, listed in the unstated-steps table of the README, and each judged
under both readings. Anything beyond that is exploratory.

## Controls (run first; failure stops the manuscript scoring)
1. DP counts and distributions equal brute-force permutations on invented paragraphs.
2. Walk sampler frequencies on invented small paragraphs within 5 binomial SDs of exact.
3. Pairs-only control: 20 uniform legal draws of the real paragraphs, scored with
   the exact upper p; at most 1/20 at p < .01.
4. Plant control: draws conditional on total triples = round(mean + 26), capped at
   the maximum; at least 18/20 at p < .01.
5. Walk-sampler mean of triples within 4 SE of the exact mean (on the manuscript).

No solver is used.
