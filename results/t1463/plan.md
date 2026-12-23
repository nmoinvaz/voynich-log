# T1463 plan: independent recount of T413f (later paragraph heads fading down the page)

Written before any count. Inputs read: results/t413f/t413f.md, T413's task row, F442. The reviewed script
(scripts/t413f_head_decline.py) and its imports are not read, imported or run until counts.csv is written.
No commit is made in this sandbox (no credentials); "committed" below means saved to results/t1463/counts.csv
and plan.md, with file hashes in run1/run2 logs.

## Hypothesis
T413f's values follow from its stated rule, recomputed by a runner who did not write T413.

## Rule as rebuilt (my reading; every step the report leaves open is in README's unstated-steps table)
- Text: ZL3b-n and IT2a-n, `ivtff/`. Layout A / B = the page header's `$L=` (Currier language).
- Paragraph: run of P-locus lines from a `<%>` line to the next `<%>`, a `<$>` line, or a non-P line.
  Head = a paragraph's first line. Only paragraphs of 2+ lines are heads.
- Page qualifies with 3+ heads. Head place 0 = page head (first head), 1, 2, 3, 4+ = later heads.
- Share = p/f glyph units over all glyph units in the head line (units cth ckh cph cfh ch sh, else one glyph).
  Primary reading: p, f, cph, cfh all count as p/f. Markup: logged loader (letters inside {...} deleted),
  [a:b] takes a, `'` dropped, `@NNN;` one non-p/f unit, `?` one non-p/f unit; committed loader (braces kept)
  reported beside it.
- Table cells: mean of per-head shares by place (4+ pooled over heads), n = heads.
- K = sum over pages, over pairs of later heads (place >= 1) of sign(place diff) * sign(share diff).
  Negative = fading. Null permutes later heads' shares within the page. p(fade) = (1 + #{K_null <= K_obs}) / (draws + 1).
- Page heads by side: pages with 2+ heads, mean page-head share by recto / verso (folio letter).
- Controls: Latin (Pliny, `dl/pliny`) poured into each qualifying page's head lines word for word (same word count
  per head line, random start per page, seeded); plant = later-head words replaced by random p/f-containing Latin
  words with a chance per place chosen so the mean share per place matches the report's planted profile.
  Pass: Latin p > .05, plant p <= .01. Latin text, pour and plant strength are not stated, so control p values are
  judged by call (pass/fail), not by digit.

## Tolerances (fixed now)
- Exact (last printed digit): page counts, head counts per place, K, mean shares (3 decimals), recto/verso page
  counts and shares (3 decimals).
- Null mean: exact value is 0 by symmetry; own value is from my draws. Match if |own - target| <=
  4*sqrt(SE_t^2 + SE_own^2) + 0.05, SE_t = SD_own/sqrt(5000), SE_own = SD_own/sqrt(own draws).
- p(fade): own draws 50,000 (seed fixed). Match if |p_own - p_t| <= 4*sqrt(SE_t^2 + SE_own^2) + 0.00005,
  SE_t = sqrt(p(1-p)/5000) at target draws 5,000 (to be checked against the code after counts). At the floor 1/(draws+1)
  or at 0/1, SE from pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2).
- Control calls: Latin p > .05 and planted p <= .01 per layout; "control-failed" overall if any layout fails.

## Deciding rows
- Voynich A rows (ZL, IT2a): pages, heads per place, mean shares, K, null mean, p; the A control calls
  (Latin passes, plant FAILS at .01 with 32 pages); the overall control-failed call.
- Exploratory (checked, not deciding): all B rows, B control calls, the recto/verso table.

## Verdict
supported if every deciding value matches and control calls follow; refuted if one fails under this reading,
with a concrete case; undecided if a check cannot run. If logged values reproduce only under the logged loader
(braces deleted), judge under it and report committed-loader values beside.

Run: cd <scratch> && nice -n 10 python3 -I -B -u scripts/t1463_recount.py <ivtff dir> <pliny xml> <out dir>
