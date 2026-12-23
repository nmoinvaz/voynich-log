# T1490 plan: independent recount of T304 (parallel reading)

Written before any count. Python standard library only. Reviewed scripts (t304_parallel.py, t286*, t287*, their imports) are not read, imported or run until the first-pass counts are frozen in results/t1490/first_pass/.

## Hypothesis
T304's values follow from its stated rule when recomputed by a runner who did not write it (F306: A+B near .3269, far .3235, +.0034 (-.0077 to +.0127), 48 sheets, 6,049 matched tokens; A 28 sheets, 1,146 tokens, .3173/.3159; B 20 sheets, 4,903 tokens, .3292/.3251; controls FILLER +.0010 (-.0078 to +.0088), PLANTED -.1128 (-.1193 to -.1060); call: not supported, parallel reading refuted).

## Mechanism framed as a scribe's process
A copyist's eye moves down the source page as his pen moves down his own. Words copied from the page written beside it would then sit at about the same relative height on both pages: near minus far < 0.

## What favors / what refutes (of the recount)
- Supports: every deciding value below matches under the stated tolerance, both controls pass as printed, and the call (CI of A+B includes 0, not below) follows.
- Refutes: any deciding value fails under the reading, with a concrete case (file:line in checks.csv).
- Undecided: a check cannot run.
- Strongest alternative to "T304 reproduces": T304's numbers depend on unstated conventions (loader, height formula, token pooling) so that the stated rule alone does not fix them.

## Rule used to rebuild (own conventions, fixed here)
Source: ZL3b-n.txt only. Page header gives $Q quire, $B bifolio, $L language (A or B), $H hand.
- Pages: those with $L = A or B and at least one paragraph line. Language of a page = its $L.
- Paragraph text: lines whose locus type starts with P (second letter of the locus code is P: @P0 +P0 =P0 *P0 =Pt @Pb +Pb +P1 +Pc +Pr). Paragraph first line: locus marker @ or *.
- Relative line height of line i (0-based) among the n paragraph lines of its page: (i + 0.5) / n. First lines count toward n and position, but their words are skipped as tokens.
- Words: remove <...> tags (but <-> and <~> become word breaks); [a:b] becomes a; words split on . and ,; any word containing ? is dropped; @NNN; kept as one symbol; apostrophes kept. Glyph units do not matter for exact string match. Loader A (logged era, T796 note): letters inside {...} deleted along with the braces, an emptied word is dropped. Loader B (current): braces removed, letters kept. Both are always reported; the one that reproduces is the judging loader.
- Top 30: the 30 commonest word types per language over all paragraph words of its pages (first lines included), ties by word text. Those types are removed from the tokens.
- Sheet: ($Q, $B) pair; near pages = ordered pairs (a, b), a != b, in one sheet, same language.
- Far pages = ordered pairs (a, b) same language, different $Q.
- Matched token: a token on page a whose word type is on page b (not top 30, not in a first line on either page). Its value = mean over b's occurrences of |h_a - h_b|. Occurrences on b also exclude first lines.
- Mean: pooled over matched tokens (all ordered pairs); near units = sheets with at least one matched token.
- CI: 2,000 resamples, percentile 2.5 and 97.5, resampling near sheets and far page pairs (unordered a,b) with replacement independently; statistic = pooled near mean - pooled far mean. Seed 1490. Own SE of an endpoint is measured over 20 seeds.

## Tolerances (written before counting)
| Value | Kind | Tolerance |
|---|---|---|
| sheets, matched tokens | exact | last digit |
| near mean, far mean, difference | exact, no draws | last printed digit (4 places) |
| CI end of A+B, A, B | draw-based | 4 * sqrt(SE_t^2 + SE_own^2) + 0.00005. SE_own = SD of the endpoint over 20 own seeds. SE_t = SE_own * sqrt(2000/2000) (target draw count = 2000 by its row; reconfirmed after reading its code) |
| Controls | printed | taken as printed unless the reports define the scribe (see below) |

Where an unstated step differs, I take the reviewed code's convention after the first-pass freeze, list it in the unstated-steps table, and judge under it. A hash-seed check (PYTHONHASHSEED 0 to 4) is run; my code sorts every set and dict so output should be byte-identical.

## Deciding and exploratory rows
- Deciding: A+B, A and B sheets, matched tokens, near mean, far mean, difference; A+B CI ends; control outcomes; the call.
- Exploratory (checked, not deciding): A and B CI ends; own stand-in controls; variants of unstated steps.

## Controls
The T286 and T287 reports name the S79 generator (fabriquer2, REGLAGES.json) and its settings but do not define the scribe's text generation, the filler vocabulary or the in-step reading. The T304 report gives only "random previous-page position" and "position sd 0.1". So the scribe cannot be rebuilt from the reports. The FILLER and PLANTED rows are taken as printed and the gate is read as printed (FILLER CI includes 0; PLANTED upper end < 0). Stand-in controls on the real Voynich pages are added as exploratory: (null) shuffle each page's token heights; (planted) set each matched token's height on page a to its match's height on page b plus Gaussian noise sd 0.1, clipped to (0,1).

## Files
scripts/t1490_recount.py (Voynich recount, controls), results/t1490/{plan.md, first_pass/, checks.csv, README.md}.
Solver not used.
