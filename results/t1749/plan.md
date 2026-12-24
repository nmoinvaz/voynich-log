# T1749 plan: independent recount of T1713 (F1807)

Issue #1355. Written and pushed before any count.

## Read so far

README.md and plan.md of results/t1713, t1712 and t1663; finding F1807; the T1663, T1712 and T1713
rows of tasks.csv. Inputs named by those plans: `results/t1607/pairs.json`,
`results/t1679/t1639_pairs.md`, `results/t442/t442b_tables.json`, and the loader sources
`scripts/t1600.py`, `t442_ivtff.py`, `t442_load.py` (read, not imported). No t1713, t1712 or t1663
script and no other output of theirs has been opened. The seven input hashes match T1663's plan.

## What is counted, step by step

* Files `IT2a-n.txt` (decides) and `GC2a-n.txt`. Current loader (braces dropped, contents kept).
* Page header `<fNNN> <!...>` gives `$L`, `$I`, `$H`; a missing value is `?`.
* Lines: loci with locator `@` or `+` and type `P*`. `[a:b]` reads a; comments, tags and braces are
  removed; words split at `.`, `,`, `<->`, `<~>`. `GC2a` units go through the T442b `GC` table.
  Apostrophes are removed. A word with `?` (rendered or native) or a native `!` is dropped. A line
  with 4 or more remaining words is kept; its first and last words are left out.
* Fifth of the line: `5 i // (n - 1)` for word `i` of `n`.
* Plume class: the 19 `ch`/`sh` twins of pairs.json `GC2a` `ch`, both files. Counted form `sh`.
* Run classes: the file's own `e` (12) and `i` (8, without `aiiin`/`aiin`) twins of t1639_pairs.md.
  Counted form the longer one.
* Stratum: language x class x twin x fifth. For a page: `E = sum n K / N`,
  `V = sum n (N-n) K (N-K) / (N^2 (N-1))`, `n` the page's tokens in the stratum; `N = 1` adds no V.
  Margins are over all pages of the file.
* Page z = `(O - E) / sqrt(V)`, plume over `ch`/`sh` tokens, run over `e` and `i` tokens together.
  A page enters with 10 or more tokens in each of the two classes and V above 0.
* r: weighted Pearson, weight = plume tokens + run tokens, weighted means over all entered pages.
* Null: 10,000 permutations of run z among entered pages of one language, `random.Random(1713)`;
  weights stay with the page. p upper = (1 + count(r* >= r - 1e-9)) / 10,001; p lower likewise
  with `<= r + 1e-9`. The same permutations for every made-up manuscript of a page set.
* Made-up copies: per class and stratum, `N` and `K` kept; one Bernoulli per token with odds
  `K/(N-K) * exp(lean of its page)`, redrawn until the total is `K`. Leans are fair coins per page.
  Calibration: plume .4, run .6 (one coin for `e` and `i`), 20 copies, seed 17131. Forecast: one
  shared .4 coin, 1,000, seed 17132. Control: the same, 20, seed 17133. Shared beside own: own
  .4 and .6 plus shared .4, 200, seed 17134. A copy counts if p upper is below .01.
* Readings beside: `e` only; `i` only; Currier B only (each with its own 10-token rule and null);
  tokens in both a plume and a run twin removed before margins; page floors plume V >= 2 and run V
  >= 1 in place of the 10 tokens; permutations within language, section and hand; the same with
  strata also split by section and hand. Forecast without shared tokens (1,000, 17132) and shared
  beside own, both files.
* Premise counts: mid-line plume tokens, run tokens, tokens in both, share of `sh` among-run words.
* Word tie "about -.01": mean r over 1,000 copies with no lean, in which the (sh, longer) label
  pairs are dealt together among tokens that share both strata (shared tokens), and labels of other
  tokens within their stratum and membership group. Seed 17490.
* Sign table: T1663's A form `ch` gives r with the sign turned and p upper = p lower above.

A step left open is taken as written here for the blind pass. After that pass is committed, T1713's
code may be read; each difference goes to unstated.csv and values are judged under its convention.

## Order

check, then calibration, forecast and control, committed and pushed, then score.

## Tolerances (fixed now)

* Exact values (pages, tokens, r, percentages): must round to the printed digits.
* p from 10,000 permutations: `4 * sqrt(SE_t^2 + SE_o^2)` + half the last printed digit,
  `SE = sqrt(p(1-p)/10000)`. Where either p is 0, 1 or the floor 1/10,001, or prints as 1.0000,
  both SE come from `pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2)`.
* Copy counts (calibration, forecast, control, power, "p above .05"): the same rule on c/n, with n
  the number of copies, times n, plus .5. Pooled SE where either share is 0 or 1. Gate counts too.
* Null center -.18: 4 standard errors of a null mean (`sd / sqrt(10000)` in each run) + .005.
* Lowest r of 200 copies -.16: 4 * sqrt(2) * bootstrap SE of my minimum (2,000 resamples, seed
  17491) + .005.
* Word tie -.01: 4 * sqrt(2) * (sd / sqrt(1,000)) + .005.
* Bounds in words ("above .99", "within 1e-9"): hold or not.
* The draw count is taken from T1713's code once read; if it differs from the above, the tolerance
  uses the code's count and the change is listed.

## Deciding rows

`IT2a`: pages 84; r -.522; p upper .9999; p lower .0002; r -.522 and p lower .0094 with language,
section and hand held (permutation reading); calibration 0 of 20; forecast 1,000 of 1,000; control
20 of 20; the three gate outcomes; the call "refuted". `GC2a`: pages 93. All other values are
compared and listed, and do not decide.

## Verdict rule

supported if every deciding value matches and the gate outcomes and the call follow; refuted if one
fails, with the concrete case; undecided if a check cannot run. A tolerance is not changed after a
value is seen. Anything tried after seeing results is labelled exploratory.

## Run

Python 3.14, standard library, one process, `nice -n 10`. Outputs are made twice and compared with
`cmp`, and again under `PYTHONHASHSEED` 0 to 4.
