# T591 plan: four tables on the desk, gamma2 kept in place of beta3 and named after r

Issue #207. Written and committed before any T591 text was generated or scored.

This is not a blind design. r to gamma2 was picked after T576 saw it, and beta3 is dropped after T585 saw its arms sit
below the desk formula.

## Hypothesis (the scribe's process)

The scribe is T581's: the Latin Bible, a deck, a short chart and four tables on the desk. He puts away beta3 and keeps
gamma2 beside alpha, beta1 and beta2. After a word ending in r the chart sends him to gamma2. The claim is that this
fits both sections' coupling and B's word types at once.

## Code

`scripts/t591_keep_gamma2.py` imports T581's chain (`t581_runon_less_lift.R`, that is T580 on T579, T572 and T565) and
edits none of it. Two things are set before each text: T565's table order (so `desk(4)` keeps the arm's four) and the
chart (`U.CHARTS[F.CHART]`, T585's method).

## Settings (fixed, no fitting)

x .5, p_h .025, p_f .85, p_o .3, cap 2 (3 on a run-on), r .05, h .4, f 0, deck exponent 2. Sections A and B, seeds
960-964.

## Deck (T565's weighting)

Weight = base x rank^-2 over the kept tables in the order below, 52 cards, at least one each. gamma2 takes beta3's rank
(4th) and keeps its own base weight 4 (beta3's is 8).

| Arm | Tables kept, in rank order | alpha | beta1 | beta2 | 4th table |
|---|---|---:|---:|---:|---:|
| T581 as is | alpha, beta1, beta2, beta3 | 45 | 4 | 2 | beta3 1 |
| keep beta3, r to gamma2 | alpha, beta1, beta2, beta3 | 45 | 4 | 2 | beta3 1 |
| keep gamma2, r2 | alpha, beta1, beta2, gamma2 | 45 | 4 | 2 | gamma2 1 |
| keep gamma2, r to gamma2 (registered) | alpha, beta1, beta2, gamma2 | 45 | 4 | 2 | gamma2 1 |

The counts are the same if gamma2 were given beta3's base weight 8, so that reading makes no difference.

## Chart

r2 is y gamma1, n alpha, l beta1, r beta1, other beta3. "r named for gamma2" is T585's `{**r2, "r": "gamma2"}`: only
the r entry changes. When the chart names a table that is put away, the scribe draws a card (T565's rule), and the
reader is told the same.

| Arm | y | n | l | r | other |
|---|---|---|---|---|---|
| T581 as is | card (gamma1) | alpha | beta1 | beta1 | beta3 |
| keep beta3, r to gamma2 | card (gamma1) | alpha | beta1 | card (gamma2) | beta3 |
| keep gamma2, r2 | card (gamma1) | alpha | beta1 | beta1 | card (beta3) |
| keep gamma2, r to gamma2 (registered) | card (gamma1) | alpha | beta1 | gamma2 | card (beta3) |

So in "keep gamma2, r2" no chart entry names gamma2: it is reached only by card.

## Controls, run first

1. "T581 as is" at B seed 910 reproduces `results/t581/B_seed910` (lines and layout) byte for byte, with the recorded
   reader share.
2. The reader recovers at least 98.5% of the letters of the control text and of all 40 new texts.
3. As T581: no shared spelling between letters, no changed edge, no written word over 3 half-units.

A failing control is control-failed: it is reported, and no text is compared with the Voynich.

## Decision rule (issue #207), on the registered arm only

Medians over seeds 960-964. "Edge and R in band" are the T448 edge-MI and R traits, as T581 counted them.
Errors are relative to the same section of the Voynich. Singletons are the `gates.py` share.

- **favored**: in both A and B, edge and R each in band on at least 4 of 5 seeds, median types and median singletons
  within 10%, median split share within 25%, and median misses B at most 1, A at most 2.
- **refuted**: A's edge (the T448 edge trait) misses on at least 4 of 5 seeds, or B's median types are off by more
  than 25%.
- **undecided** otherwise.

The other three arms decide nothing. An undecodable registered text means favored cannot be reached.

Also reported, deciding nothing: `gates.py` edge excess, edge MI, R, types, singletons, length CV, split share, h2
(characters and glyphs), near-repeat excess, all 12 traits and per-seed misses, reader share.

## Can the evidence go both ways?

Yes. T581's A overshoots coupling (+.206 against +.138) and T585's six tables give +.134, so the registered arm's A can
land in or out of band. Types were 2,496 for T581's B (+8%); gamma2 gets fewer cards than it might and draws replace two
chart entries, so B types can move either way, and coupling in B may fall below band.

## Abstaining

Seeds are not replaced or added. A text with no unambiguous spelling is recorded as undecodable. Anything chosen after
seeing results is labeled exploratory.

Plaintext: Latin Bible, `vx.bible`, the first 60,000 words (Genesis on); 56,000 letters used.
Run: `PYTHONHASHSEED=0 nice -n 10 python3 -P -s -B`, at most two processes.
