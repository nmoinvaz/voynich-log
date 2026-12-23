# T1276 plan: independent recount of T806

Written before any count. Sources read: issue #879, `results/t806/plan.md`, `results/t806/README.md`
and F901. No T806 script or log has been opened. The session has no memory of T806's code. The
project's handover notes hold T806 entries, which were not opened.

Runner: Mac mini, `python3.14 -I -B`, one process at `nice -n 10`. The issue names surface-laptop-4
and Python 3.10; the coordinator reassigned it.

## Inputs

`~/Source/voynich-log/dl/ivtff`. The sha256 of both files match T806's plan.

| Text | File |
|---|---|
| ZL | ZL3b-n.txt |
| IT2a | IT2a-n.txt |

## Parse

1. A page header `<fNNx>` carries `$L`. B is `$L=B`, A is `$L=A`.
2. A line is one locus whose type code starts with `P`, in file order.
3. Remove `<!...>`, `<%>`, `<$>` and `<@H=n>`. `<->` and `<~>` are drawing gaps and separate words.
4. `[a:b]` gives `a`. Drop `{`, `}` and `'`. A comma is a space. Split on periods and spaces.
5. Units: `@nnn;`, `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh`, else one character. Length is units.
6. Position is the word's index in its line, from 1, counting every written word.
7. Eligible: position 3 to second-last, not directly before or after a gap, no `?`.

## Statistic

- Pairs k apart: eligible words at positions p and p+k of one line, k = 1, 2, 3. A pair two or three
  apart may straddle a gap.
- Residual: length less the page mean over eligible words, then less the mean of that over all
  eligible words at the same position. Position means pool the pages of one language in one file.
- V: mean squared residual over eligible words, of the arrangement in hand.
- Null (not stated by T806's plan; my guess): exchange lengths among eligible slots of the same page
  whose word has the same first unit. Residuals are redone in every draw.
- E_k = (mean product of pairs k apart / V) less its null mean. The raw ratio is also reported.
- D = E1 - (E2 + E3) / 2.
- L: the same as E1, over pairs one apart where both words are longer than the page median.
- p = (1 + draws at or above the observed) / 1000, from 999 draws.
- Placebo: pairs (line j position p, line j+2 position p+k), lines being the page's P lines, both
  words eligible, the same residuals and null.
- Doubtful spaces: commas in B's P lines, as a share of commas plus periods.

Seeds are my own (`random.Random(1276...)`), not 806.

## Tolerances

- Exact counts (pairs, doubtful spaces): equal.
- Values with no draws in them: equal at the printed digits.
- Draw-based values: within 3 Monte Carlo standard errors from my draws, plus half the last printed
  digit.
  - p: SE = sqrt(q(1-q)/999), q = my p.
  - E_k, D, L less a null mean: SE = null sd / sqrt(999).
  - Gate calls of n runs: SE = sqrt(n q(1-q)), q = (my calls + 1) / (n + 2).
  - Split mean E1: SE = sd over my runs / sqrt(n).

## Which rows decide

Deciding, per file (ZL, IT2a):

- B and A pairs one apart.
- B: E1, E2, D, their p values, L's p value.
- A: D and its p value.
- Placebo on B: D p and E1 p.

Reported but not deciding: E3, L's value, A's E1, E2, L and their p values, the doubtful-space count,
the split-words E1, L on the placebo, and the gate calls.

## Verdict

From the issue: **supported** if every deciding value matches; **refuted** if one fails under the
reading below, with a concrete case; **undecided** if a check cannot run.

## Order

1. Commit and push this plan.
2. Parse, count and score. Commit and push the first pass.
3. Read T806's code. List each step this plan left open in `unstated.csv` with its effect, and judge
   under the code's convention.
4. Gate arms (not deciding), in my own code under those conventions.
5. `checks.csv`, two runs compared with `cmp`, README.
