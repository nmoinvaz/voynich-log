# T1346 plan: recount of T668 (opening chain by hand)

Written before any count. Read so far: issue #949, T668's task row, finding F760, results/t668/t668.md and plan.md. No T668 or T658 code, .json or .log has been opened. The report's numbers are therefore known; the parse below is fixed before they are tested.

## Parse

1. Files: `~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` (decides) and `IT2a-n.txt` (decides too, since the issue names both).
2. Page headers give `$H` (hand) and `$L` (language). Pages without `$H` are left out.
3. Lines: every locus whose type starts with `P` (P0, P1, Pb, Pc, Pr, Pt), in file order.
4. Paragraphs: a new one starts at a line holding `<%>`, after a line holding `<$>`, and at each new page.
5. Clean a line: drop every `<...>` tag, take the first reading of `[a:b]`, drop `{` `}` `'` and `@nnn;` codes. Leading spaces (`.` `,`) are skipped.
6. Opening: `ch` or `sh` if the line starts so; else the first letter among `o d y s q`; anything else (gallows, bench gallows, `?`, other) is a class outside the seven pairs.
7. Pairs: y>o, y>d, o>q, d>q, s>q, q>ch, q>sh, counted on adjacent lines of one paragraph, upper line first.
8. Exact expectation: analytic mean under a uniform shuffle of each paragraph's middle lines (first, second and last fixed).
9. p: 10,000 such shuffles per hand, `Random(1346)` restarted for each hand, (1 + #null >= O) / 10,001.
10. Gate (beside, out of the issue's scope): planted total round(1.3701 E); hill climb over swaps of middle lines on 20 fresh shuffles; detection is p < .01; 20 unplanted shuffles give false positives. Cut is the smallest total with p < .01. Lines < 50 are not gated.
11. Hand 1 against A: pages with `$L=A` and a hand other than 1. Davis reading: ZL3b with f85r2 moved to hand 4.

## Tolerances

- Exact counts (paragraphs, lines, pairs, O, planted total): exact.
- Deterministic decimals (E, per-pair E, O/E): within half the last printed digit.
- Draw-based: within 4 sqrt(SE_target^2 + SE_own^2) plus half the last printed digit. p: SE = sqrt(p(1-p)/10000). Null mean: SE = sd/100. Null sd: SE = sd/sqrt(20000). Cut: SE = sd sqrt(.01 x .99/10000)/0.02665. Detected and false of 20: binomial SE at the printed rate (false uses rate .01).
- Unprinted p (hand 5, A minus 1) has no check.

## Deciding rows

For ZL3b and IT2a, hands 1, 2, 3: paragraphs, lines, adjacent pairs, exact total E, total O, O/E, p, each of the seven pairs' O, E and O/E; the same values where F760 quotes them; and the call "shared" (p < .01 in hands 1, 2 and 3, taken as testable as the issue sets the gate aside).

Beside, not deciding: gate rows, hand 5, A minus 1, hand 4, the Davis reading, T658's pooled counts.

## Decision

supported if every deciding value matches and the call follows; refuted if one deciding value fails, under the reviewed code's convention where T668 leaves a step unstated, with a concrete case; undecided if a check cannot run.
