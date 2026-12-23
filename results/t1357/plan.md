# T1357 plan: independent recount of T163 (written before any count)

Inputs read before this plan: T163 section of results/t162_169.md, task rows T163, T159, T1357 and F165, F161 text. The scripts t162_169.py and t156_161.py were not opened.

## Hypothesis
T163's values follow from its stated rule when recomputed independently: first-line against later-line word JS, computed within word-length bins and averaged by token weight, is .416 (A) and .309 (B) against null means .325 and .229 over 200 random-line draws, p .005 each; Latin control .207 against .209, p .826.

## Favors / refutes
- Favors: every deciding value below matches under the conventions listed, and the calls follow (A and B p < .01; Latin p >= .05).
- Refutes: one deciding value fails under that reading, shown with a concrete case.
- Undecided: a check cannot run.
- Strongest alternative: the numbers come from an unstated convention the task text cannot fix (length unit, weights, paragraph definition). That is a plan defect, reported in the unstated-steps table, not a failing check.

## Rule (own reading)
1. ZL3b-n, P-type loci only. A paragraph runs from a line carrying `<%>` through the line carrying `<$>`. Page language from `$L` (A or B). Paragraphs of 2+ lines only.
2. Words: strip `<..>` inline markup; `[a:b]` takes a; `{x}` keeps x; `@NNN;` is one glyph; apostrophes dropped; split on `.`, `,`, `<->`, `<~>`; tokens with `?` dropped.
3. Word length in glyph units, with cth, ckh, cph, cfh, ch, sh each one unit.
4. Observed: first group = first line of each paragraph minus its first word. Later group = lines 2 on, all words.
5. JS (base 2, no smoothing) between the two word distributions within each length bin (each distinct length). Bin weight = tokens of both groups in the bin; bins missing either group are skipped and weights renormalized.
6. Null: per paragraph pick one line uniformly, drop its first word, use it as first group; all other lines are the later group. 2000 draws (own), seed fixed. Also a 200-draw run at the target's design. p = (1 + #null >= obs) / (draws + 1).
7. Latin: Latin.xml `<seg id=...>` verse texts in file order, lowercased, whitespace tokens, first 60,000 words, 5-line paragraphs of 8-word lines (1500 paragraphs). Length in characters. Same observed and null steps.

## Tolerances (fixed now)
Printed digits are 3 decimals, so half a last digit is .0005.
- Observed JS (A, B, Latin): exact at 3 decimals (deterministic).
- Null mean: |own - target| <= 4 * sqrt(SE_t^2 + SE_o^2) + .0005. SE_o = sd(own null)/sqrt(own draws). SE_t = SE_o * sqrt(own draws / 200) (not reported).
- p: |own - target| <= 4 * sqrt(SE_t^2 + SE_o^2) + .0005, SE = sqrt(p(1-p)/draws), SE_t from the target p and 200 draws. A p at the floor (1/(draws+1)) matches a target at its floor.
- Calls: A p < .01, B p < .01, Latin p >= .05.

## Deciding rows
Observed JS A, B, Latin; null mean A, B, Latin; p A, B, Latin; the three calls. Counts (tokens, paragraphs, bins) are reported but the target prints none, so they do not decide.

## Controls
Latin run first; if it fails its call (p < .05), report control-failed and do not score the Voynich.

## Exploratory
After the primary result, a grid of alternative conventions (comma as join, length in letters, weight by first-group tokens, base e, ...) is labeled exploratory. The reviewed script is read only after counts.txt is written.
