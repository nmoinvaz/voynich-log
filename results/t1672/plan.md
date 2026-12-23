# T1672 plan: recount of T1663's page lean with the word held fixed

Issue #1275. An independent recount. No decoding: word forms and their places are counted.

Written, committed and pushed before any count. "Choice" marks a step the allowed texts leave open.

## What has been read

* `results/t1663/README.md` and `plan.md` (`origin/runs/i1266-t1663`).
* `results/t1607/plan.md` (`origin/runs/i1210-t1607`), `results/t1600/plan.md`
  (`origin/runs/i1203-t1600`).
* The T1663, T1607 and T1672 rows of `tasks.csv`, and issue #1275.
* Data: the two transliteration files and `results/t442/t442b_tables.json`, which is on no read list
  but is needed to read `GC2a` in EVA.
* The auto-memory index shown at session start, and six notes on the solver build, tolerances, the
  line loader, paused jobs and home paths. No note on T1663, T1632, T1649, T1607, T1600 or T1645.
* No t1663 script, log or JSON, no loader script, and no `results/t1607/pairs.json`. This session
  has no memory of T1663's code.

## Data

| File | SHA-256 |
|---|---|
| `dl/ivtff/IT2a-n.txt` (decides) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

The solver was rebuilt at task start (commit 73d38a1c). This task does not call it.

## Loader (my own, in `scripts/t1672.py`)

1. A page header `<page>` line gives `$L`, `$I`, `$H`. A missing value is `?`. A page is that id.
2. Lines: loci with locator `@` or `+` and a type starting `P`.
3. Comments `<!...>` are removed. Words split at `.`, `,`, `<->` and `<~>`. Other `<...>` marks are
   removed. `[a:b]` reads `a`. Braces and apostrophes are removed, their letters kept.
4. A word with `?` or `!` is dropped. A line needs 4 kept words.
5. `GC2a`: each v101 unit (one character or one `@nnn;` code) is rendered with the `GC` table. A unit
   not in the table gives `?`, and the word is dropped.

Choice: `?` and `!` are looked for after an alternative is taken. Choice: an inline `<@H=...>` does
not change the page's hand.

## Twins

Rebuilt from `GC2a` mid-line type counts (neither first nor last word), each side with 30 or more.
`ch`: A starts `ch`, B has `sh` there. `o`: A starts `o`, B is `q` + A. `t`: A holds `t`, B is A with
one `t` read as `k`. The same `GC2a` lists serve both files. Expected sizes: 19, 23, 25.

## Counts

* Tokens: mid-line words that are a side of a twin. A word in two pairs counts once in each.
* Stratum: `$L` x pair x twin x fifth `5i // (n - 1)`.
* Cell: page x pair. `O` A tokens, `E` sum of `nK/N`, `V` sum of `n(N-n)K(N-K)/(N^2(N-1))`, 0 when
  `N` is 1. A cell enters with `V >= 2`, in exact fractions. `z = (O-E)/sqrt(V)`; the statistic is the
  mean of `z^2`.
* Null: 10,000 permutations of labels within strata, `random.Random(1663)` per file and per
  stratum set. p = (1 + hits)/10,001 with a 1e-9 slack. 99th percentile: the 9,900th smallest.
* Forecast: 1,000 planted copies, `random.Random(16631)`. Control: 20, `random.Random(16632)`. Bars:
  970 and 18 above the null 99th percentile.
* Plant: one fair sign per page per copy. In each stratum the number of A tokens on plus pages is
  drawn from Fisher's noncentral hypergeometric with odds `exp(.4)` on plus and `exp(-.4)` on minus
  pages, then placed at random within each side. Choice: this is the same distribution as the plan's
  redrawn Bernoulli, sampled from its exact probabilities.
* Section and hand held: strata also split by `$I` and `$H`.
* Also: per pair, per Currier language (cells of A pages, of B pages), `GC2a` whole, and the 9,642 and
  4,450 token counts, counted both as (token, pair) memberships and as places.
* Spearman (average ranks for ties) of the ch/sh `z` with the page's e share minus its stratum's, and
  of `|z|` with its total variation distance. Vowels from `GC2a`: every `(ch|sh)[eoay]` in the words
  of all `P*` loci. Choice: `?` and `!` words dropped, no line minimum, pages with 20 or more, strata
  `$I` x `$L` x `$H` with 2 or more such pages, stratum share pooled over its pages, this one
  included. Expected: 182 pages.

## Tolerances

* Counts, `E`, `z`, mean `z^2` and Spearman values: equal at the last printed digit.
* Draw-based values: `|T - O| <= 4 sqrt(SE_T^2 + SE_O^2)` + half the last printed digit.
  * Shares (p, copies above the 99th percentile): binomial SE at each run's own share and draw
    count. Where either share is 0 or 1, or p sits at its floor, both SEs use
    `pbar = (hits_T + hits_own + 1)/(n_T + n_own + 2)`. For a count of copies, half the last digit is
    half a copy.
  * Null median, 99th percentile and largest: the SE of that order statistic of `n` draws is its
    standard deviation over 1,000 resamples of `n` from a pool of 100,000 more permutations (seed
    167201). The forecast and control low, median and high use a pool of 20,000 more planted copies
    (seed 167202). Choice: the issue names no SE for an order statistic. `n` is the target's draw
    count, and both SEs are this one.
* A gate passes or fails by my own count against its bar. If my count and T1663's fall on two sides
  of a bar while matching within tolerance, the gate is reported as at the bar and not as a failure.

## Deciding rows

`IT2a` only:

* 311 cells on 148 pages.
* Mean `z^2` 3.544 (3.54); null median .998, 99th percentile 1.192, largest 1.312; p .0001.
* Forecast 1000 of 1000; its copies' 1.805, 2.257, 2.827. Control 20 of 20; its copies' 2.001, 2.464.
* Mean `z^2` 2.85 with section and hand held, which the issue's hypothesis names.
* Both gate outcomes and the call: supported if p < .01, refuted if p > .05, else mixed.

Every other number in the README is checked and reported. A failure there is a text or value slip
and does not decide.

## Decision

**supported** if every deciding value matches and the gates and call follow. **refuted** if one
fails, with the failing case. **undecided** if a check cannot run.

A step the texts leave open takes the reviewed code's convention once that code is read, after the
counts are pushed. Each is listed in `unstated.csv` with its effect.

## Runs

`python3.14 -I -B`, standard library, one process, `nice -n 10`. The issue names another machine and
Python 3.10; this run is on the Mac, as the coordinator asked. The counts are made twice and
compared with `cmp`; `-I` leaves the hash seed random in each.
