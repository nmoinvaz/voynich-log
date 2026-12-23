# T1485 plan: recount of T396

Written before any count.

## Read so far

The issue, results/t396/t396.md and run.log, results/t395/t395.md and
run.log, the T395 and T396 rows of tasks.csv, finding F419, and the
docstrings (not the code) at the top of scripts/t395_slot_columns.py and
scripts/t396_slot_carry.py, because the reports do not state the slot
rule. No other code or output of T395 or T396 is opened before the blind
pass is pushed.

Seeing the reports means the logged values are known. The line and pair
convention below was checked for plausibility against the printed token and
pair counts.

## Parse

- Files: dl/ivtff/ZL3b-n.txt and IT2a-n.txt. Every locus type. Each locus
  is one line. Currier class is the page header's $L (A or B).
- Remove <!...>, <@...>, <%>, <$>. Every other <...> (such as <->) splits
  words. [a:b] takes a. Split on period, comma and spaces.
- Braces: two loaders. "keep" drops the brace characters and keeps the
  letters. "drop" deletes the braces with their letters (the loader as it
  may have run when T396 was logged).
- A word with any character outside a-z does not conform.
- Units, longest first: cfh ckh cph cth, ch sh, then single letters. Core:
  k t p f ckh cth cph cfh. Mantle: ch sh e. Crust: every other unit.
- One core: before it crust* then mantle*, after it mantle* then crust*.
  No core: crust* mantle* crust*; with a mantle, mantle block is the mantle
  suffix, leading crust the crust prefix, trailing crust the crust suffix.
  Crust only: crust suffix. Anything else does not conform.
- Pairs: two words adjacent in a line that both conform. A non-conforming
  word breaks the chain.

## Counts

- Per slot carry: share of pairs with the same value (empty counts as a
  value). Step: number of differing slots; one-slot share. Order: over
  one-slot pairs, group by (slot, first value); sum of the largest
  successor count over groups, divided by the number of one-slot pairs.
- Null: shuffle all words of each line (non-conforming ones too), recount.
  O/E = observed / mean over shuffles. 2,000 shuffles for Voynich, 200 for
  each generator run.
- Generators fill ZL A's line lengths (all words, so every generated pair
  counts) and use ZL A conforming tokens.
  - Odometer: ring = a slot's distinct values in order of first use; all
    start at the first value; each word turns the crust suffix one step,
    carrying to mantle suffix, core, mantle prefix, crust prefix. One run
    over the whole stream.
  - Copy-modify: first word drawn from slot marginals; then with p .6 copy
    the previous word, else one of the up to 8 before it (uniform), and
    redraw one of the 5 slots (uniform) from that slot's token marginals.
  - Independent: every slot from its token marginals.
- Copy-modify and independent: 40 seeds. The odometer words are fixed; its
  null is repeated over 40 seeds.
- Timm's row is taken as printed and not recounted.
- Labels as the T396 row: odometer-like order >= .5 and order O/E >= 1.5;
  copy-like carry O/E >= 1.2 in >= 3 of 5 slots; fresh choice all carry O/E
  in .9-1.1; else undecided. Controls pass if the odometer is odometer-like,
  copy-modify is copy-like and not odometer-like, and independent columns
  have all carry and order O/E in .9-1.1.

## Tolerances

- Pair counts: exact. Voynich order (observed share): equal at 2 decimals.
- Draw-based values (every carry O/E, step O/E, order O/E, and generator
  order): |T396 - recount| <= 4*sqrt(SE_t^2 + SE_own^2) + 0.005.
  - Voynich O/E: SE_own = O/E * cv / sqrt(2000), cv = sd/mean of the null
    statistic; SE_t = SE_own * sqrt(2000/200).
  - Generator values: sd = spread over the 40 seeds; SE_t = sd (T396 one
    run), SE_own = sd/sqrt(40); recount value = seed mean.
  - A value printed nan matches nan.
  - Draw counts are replaced by those T396's code ran once it is read.
- Shares at 0 or 1: SE from the pooled share as in the issue.
- Hash seeds: no own count depends on set order. If T396's code does, run
  hash seeds 0 to 4.

## Deciding rows and rule

Deciding: all pair counts; the three controls' carry, step, order and order
O/E values and their labels; Voynich observed order; control outcomes; the
call control-failed. A control outcome follows if the label of the seed-mean
values equals T396's; the share of seeds giving that label is reported.

Not deciding (exploratory in F419): Voynich carry, step and order O/E, their
labels, F419's ranges, T395's coverage. They are still checked.

supported: every deciding value matches and the control outcomes and call
follow. refuted: one fails, with a concrete case. undecided: a check cannot
run. Judged under the "keep" loader unless the logged values reproduce only
under "drop"; then judged under "drop" with "keep" reported beside.
Where T396's code takes another convention at an unstated step, its
convention is judged and listed in unstated.csv.
