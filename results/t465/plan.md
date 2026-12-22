# T465: hand test by bifolio inside mixed quires

Written before any scoring. Only page headers, page counts and bifolio pairings were read
(`results/t465/layout.json`).

## Hypothesis

A scribe at his desk writes whole sheets. Davis's hands then change at bifolio boundaries, and two
bifolios of one quire differ in glyph bigrams by hand, with quire topic held fixed.

## Bifolio pairing

Leaf f in a quire spanning folios lo..hi pairs with leaf lo+hi-f (leaf i with leaf n+1-i). Pages
without paragraph text are dropped. Hand of a bifolio = most common `$H` among its pages.

Check run before scoring: in all 20 bifolios of D, E, F, G, H and Q, the pages carry one hand, so the
pairing agrees with Davis's labels. This is partly circular, since she labels by bifolio.

| Quire | Leaves | Bifolios with text | Hands (bifolios) | Relabelings |
|---|---|---:|---|---:|
| D | f25-f32 | 4 | 1 x3, 2 x1 | 4 |
| E | f33-f40 | 4 | 2 x2, 1 x2 | 6 |
| F | f41-f48 | 4 | 5, 1 x2, 2 | 12 |
| G | f49-f56 | 4 | 1 x3, 2 x1 | 4 |
| H | f57-f66 | 2 | 5, 3 | 2 |
| Q | f93-f96 | 2 | 1, 3 | 2 |

Irregular quires:
- H has leaves f59-f64 missing, so only the outer pairs f57/f66 and f58/f65 are visible. f57v and
  f65r carry no paragraph text. Its bifolios span sections (H, T, S), so topic is not fixed there.
- Q is four leaves; f95 is a foldout of four text panels (f95r1, r2, v1, v2).

## Problems found in the design before scoring

1. **Per-quire p < .01 is impossible.** A quire has 2 to 12 relabelings, so the smallest p is 1/12.
   The issue's rule ("p < .01 in at least 2 mixed quires") cannot be met, and "p > .2 in all" is
   nearly automatic. T459 required at least 100 relabelings per test; no single quire reaches it.
2. **Hand equals language in 5 of 6 quires.** Hand 1 is always Currier A; hands 2, 3 and 5 are B.
   In D, E, G and Q a relabeling of hand is a relabeling of A/B. Only F has two hands in one language
   (5 and 2, one bifolio each; 2 relabelings). A significant result therefore cannot favor hand over
   language. Language is the strongest alternative, and the data cannot separate it.

## Rule

The rule from the issue, applied as written: supported if p < .01 in at least 2 mixed quires,
refuted if p > .2 in all. By problem 1 this rule cannot return "supported", so the verdict is
**untestable** whatever the scores are.

Added before scoring, as a description and not a verdict: a pooled test over the six quires. Labels
are permuted only inside each quire (all 4,608 combinations, enumerated). Statistic: for each quire,
the T459 statistic (between- minus within-hand mean Jensen-Shannon divergence of page glyph bigrams,
word edges included, averaged over hand pairs) computed on that quire's pages only; pooled value =
mean over the six quires. p = share of relabelings with a pooled value >= observed (observed
included). Secondary, report only: the same on word types; and the pooled value without H.
If this reaches p < .01 it shows that bifolio labels carry bigram signal inside quires. By problem 2
it does not attribute that signal to hand.

## Controls, run first

- **Positive (design-matched):** the real quire layout and label pattern (hand 1 = x; hands 2, 3, 5 =
  y; in H hand 5 = x, hand 3 = y). Each slot gets a random hand-1 herbal bifolio drawn without
  replacement from quires A-G, O and Q (one language, one hand). In y slots, a share f of `o`
  becomes `a`. Score with the pooled test. 20 draws per f = 0, 1, 2, 5, 10, 20, 40%.
  **Passes** if f = 5% reaches p < .01 in at least 16 of 20. Draws overlap (the pool is about 25
  bifolios), so they are not independent.
- **Negative:** 20 random within-quire relabelings of the real texts; at most 2 may reach p < .05.
- If a control fails, report it and do not score the Voynich.

## Exploratory (after the primary, labeled so)

- Language-fixed contrast in F (hand 5 vs hand 2, both B): observed bigram JSD between the two
  bifolios compared with JSD between same-hand B bifolios of E. No p-value; two units.

## Mechanism

A scribe ruled and wrote a sheet at a time; a bifolio is the physical unit that changes hands.
Planted o->a stands for one scribe's habit of spelling.
