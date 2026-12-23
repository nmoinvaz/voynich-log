# T1258 plan: recount of T701

Written before any count. Read so far: results/t701 plan.md, t701.md, notes.md, findings.csv F780
(the search for F780 also showed the F1200 replay row) and issue #861. IVTFF file headers and locus
types were inspected to write the parse. No T701 script, JSON or log has been opened.

## Inputs

~/Source/voynich-log/dl/ivtff/ZL3b-n.txt (sha256 bf5b6d4ac1e3...) and IT2a-n.txt (7f27a8b0feed...).

## Parse steps (first pass, natural reading)

1. Page header `<fNr> <! ... $I= $H= ...>`. Hand is the reading's own `$H`; pages without it are left
   out. Section is ZL3b's `$I`, used for both readings.
2. Lines are all loci whose type starts with P (P0, P1, Pb, Pc, Pr, Pt), in file order.
3. A paragraph opens at `<%>` (or at a P line when none is open) and closes after the line with `<$>`
   or at the end of the page.
4. Line cleaning: drop `<!...>`, `<%>`, `<$>`; `<->` and `<~>` become separators; `[a:b]` takes a;
   braces dropped; `@nnn;` becomes one unknown glyph; leading separators `.` `,` and spaces dropped.
5. A line's class is `ch` or `sh` if the text starts with those letters, else its first character.
6. Seven pairs, upper line first, adjacent lines of one paragraph: y>o, y>d, o>q, d>q, s>q, q>ch, q>sh.
7. Null: in each paragraph the first, second and last lines stay; the other lines are shuffled.
8. Expected counts are computed exactly (no draws) from that null.
9. Groups: (hand, section) with at least 30 paragraphs and 50 lines. Pools: each section over hands
   with a `$H`, and hands 2+3 in section H with `$L=B`; same floor.
10. p = (1 + null >= observed) / 10001, 10,000 draws, my own seed 1258 (not T701's 701).
11. Planted target round(1.3701 x exact E). Plant: on a fresh shuffle, try random swaps of two middle
    lines of one paragraph, keep those that raise the total, stop on reaching the target (give up
    after 200,000 tries). Cut: smallest total with p < .01 against the null. 20 plants and 20
    unplanted shuffles, as T701. Testable: at least 16 of 20 plants detected.
12. Verdict per hand as T701's plan states it.
13. Extra checks: all ZL3b paragraphs pooled should give 647 observed over 472.21 expected (T658's
    ratio); hand sections should add to each hand's total.

## Values and tolerances

Exact (must match as printed, after rounding to T701's printed digits): paragraphs, lines, observed
counts (total and per pair), expected counts, O/E, planted target, planted ratio, gate label, group
list and hand verdicts, and the numbers quoted in the notes and F780.

Draw-based (3 Monte Carlo standard errors from my draws, plus half a unit of the last printed digit):

| Value | Standard error |
|---|---|
| p | sqrt(p(1-p)/10000), p from my null |
| Cut | SE of the 0.99 quantile: half the spread between the order statistics at 0.99 -+ sqrt(.99x.01/10000) of my null; at least 0.5 |
| Completed, Detected (of 20) | sqrt(20 q(1-q)), q = (k+0.5)/(R+1) from R = 1000 plants of mine |
| False (of 20) | sqrt(20 f(1-f)), f = share of my null at or above the cut |

## Unstated steps

After the first counts are pushed I read T701's code and the loaders it uses. Every step where the
convention differs from, or settles, the reading above goes into unstated.csv with its effect, and
the numbers are judged under the reviewed code's convention. First-pass output is kept.

## Decision rule (issue #861)

supported if every exact value matches and every draw-based value is within tolerance; refuted if one
fails under that reading, with a concrete case; undecided if a check cannot run.

The final run is made twice and must give byte-identical output.
