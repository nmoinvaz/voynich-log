# T1555 plan: recount of T290

Written before any count.

## What is counted

- The 43 swap weights from ZL B.
- The 40 search trials on seed 1, the best setting and its misses.
- Test seeds 21 to 23: page style, share of features above 2, the four medians, D at 24 to 6,144,
  rise, S79 misses (13 measures), the three drift bars, and the call.
- The Voynich B row.

## Shared code, imported unchanged

fabriquer.py (RETOUCHES and tables), fabriquer2.py (section, varier, note), batterie.py,
REGLAGES.json, INTERVALLES2.json, scripts/mx.py, scripts/t275_scalefree.py and
scripts/t280_s79_pages.py (row). Their imports come with them.

## Parse and build steps

1. ZL B words: the S79 loader, `batterie.voynich("ZL", "B")`, unreadable words dropped.
2. Swap weight of (a, b): 1 + the number of ordered pairs (x, y) of distinct types, x != y, where y
   is x with one occurrence of a in "^x$" replaced by b.
3. Weighted retoucher: as fabriquer.retoucher, the swap drawn with `r.choices(RETOUCHES, weights)`.
4. Near-the-pen copying: as fabriquer.fabriquer, except two branches.
   - Page branch: distance d = 1 + floor(ln(1-u) / ln(1-1/60)), source = word
     max(0, written - d) of the page. The run copy continues from there.
   - Fallback: with a previous page and u < 0.8, a uniform word of that page; else the master list.
5. Search: base REGLAGES.json is trial 0; trials 1 to 39 are `fabriquer2.varier(base, rng)` with
   rng = Random(20261220); generation seed 1; 8 shuffles in the S79 measures.
6. Score: S79 misses + drift misses, ties by the S79 distance of `fabriquer2.note`.
7. Test: best setting, seeds 21, 22, 23, 30 shuffles (the battery default).
8. Drift bars against this run's unrounded Voynich B: page style within 25%; rise within 0.10;
   D at 24, 384 and 6,144 each within 0.10.
9. Call: supported if mean S79 misses <= 2 and each bar holds in >= 2/3 seeds; partial if all bars
   hold and mean misses < 5.0; else not supported.

The S79 word-order measure depends on set order. The run uses `env PYTHONHASHSEED=K python3.14 -B -s`
for K = 0 to 4. K = 0 is run twice and compared with cmp. Judged values are from K = 0; the spread is
reported.

## Tolerances

- Exact: swap weights, Voynich B row (to printed digits), best setting (all eleven values), call,
  and whether each drift bar holds in >= 2/3 seeds.
- Draw-based (test seeds): compare the means over the three seeds, within
  4 * sqrt(SE_target^2 + SE_own^2) + half the last printed digit, SE = sample sd / sqrt(3).
  Target SE comes from the three printed seed values.
- Shares that sit at 0 or 1 in either run (drift bar counts): SE from the pooled share
  (hits_target + hits_own + 1) / (3 + 3 + 2). Otherwise sqrt(p(1-p)/3).
- Feature share is a share over features. It is judged as a draw-based value over seeds.

## Deciding rows

All swap weights; the Voynich B row; the best setting; the test-seed means (page style, share, four
medians, D at nine lengths, rise, S79 misses); the three drift bar shares and outcomes; the call.
T290 ran no control of its own, so there is no control outcome to reproduce.

Reported but not deciding: single trial rows, single test-seed values, the best trial's misses, the
names of missed measures, and the figure quoted from T287.

## Decision

supported if every deciding value matches and the call follows; refuted if one fails, with the
concrete case; undecided if a check cannot run.

The first pass uses the steps above as written. Where T290's code then shows a different convention,
it is listed in unstated.csv and the values are judged under that convention.
