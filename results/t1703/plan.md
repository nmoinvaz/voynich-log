# T1703 plan: independent recount of T1693

Issue #1307. Recount of T1693 (F1724). No decoding: word forms and their places are counted.

Written and pushed before any count.

## What has been read

* `results/t1693/{README,plan}.md`, `results/t1607/{README,plan}.md`, `results/t1600/plan.md`, the
  T1693 row of `tasks.csv` and the F1724 row of `findings.csv`. The `grep` that found the rows also
  printed the start of the T1607 row.
* The head of `STRUCTURE.md`, which does not mention T1693.
* The keys and table of `results/t442/t442b_tables.json` (a listed input), the head of `IT2a-n.txt`,
  and the SHA-256 of the inputs.
* No `t1693`, `t1607`, `t1600` or `t442` script, and no JSON output of T1693, in this session.
* **Not blind on the loader.** Memory notes from earlier sessions on this laptop say that other
  recounts read `t1600.py` and `t442_ivtff.py`. They record that the loader keeps letters inside
  braces and that `t1600` shuffles hold first and last words fixed.

## Inputs

`<dl>/ivtff/{IT2a-n,GC2a-n,ZL3b-n}.txt` and the `GC` table. SHA-256 match the T1693 plan (the table's
against the git blob, as the working copy is CRLF).

## Rule as rebuilt, with my choices

* Loci: locator `@` or `+`, type starting `P`, all pages with `fRos`.
* Comments, tags, braces and apostrophes go; letters inside braces stay. `[a:b]` reads `a`.
* Words split at `.`, `,`, `<->`, `<~>`. A word with `?` or `!` is dropped. GC2a is rendered to EVA
  one unit at a time (a character or `@nnn;`); an unmapped unit drops the word. A line needs 4 kept
  words. Glyphs: `cth ckh cph cfh ch sh`, `@nnn;`, or one character.
* Twins: ch (`ch-` / `sh-`), o (`o-` / `qo-`), t/k (one `t`, also in `cth`, read as `k`), each form 30
  or more mid-line tokens, per file.
* Neighbors: next to each other as written, separator only `.` or `,` (so `<~>` breaks too), both kept.
* Unit: neighbors in two different twins of one glyph pair. Choice: if a word is in two twins of one
  glyph pair, the more frequent twin is taken; the count of such words is reported.
* GC2a: no unit from a locus id where `ZL3b` or `IT2a` marks `<->`.
* Third: `min(2, 3i // (n-1))` over kept words. Stratum: twin x page x third, all tokens.
* Agreements: both A or both B. Expected and p: the second word's form redrawn within its stratum,
  10,000 draws from the exact hypergeometric law, `random.Random(1693)`,
  p = (1 + draws >= observed) / 10,001. Exact p: integer convolution of the same laws.
* Forecast: redeal forms within strata; in reading order each unit's second word takes the first
  word's form with probability c. c by 20 bisection steps to mean excess share .03 over 200 copies.
  1,000 copies; p < .01 when `(observed - .5 - mean) / sd > 2.3263`. 1,000 more at c = 0.
* Control: 20 planted and 20 unplanted copies, 10,000 draws each.
* Distance d: written places differ by d (dropped words count as places), both ends kept, no gap
  between. Line break: last written word to first written word of the next locus number on the page,
  with no `<$>` or `<%>` between. Currier from `$L`.

## Tolerances

* Exact match: twin counts, units, observed agreements, exact p (to .00005).
* Draw-based (p, expected, excess, c, forecast share, control counts): within
  `4 * sqrt(SE_target^2 + SE_own^2)` plus half the last printed digit. An exact value of mine has
  `SE_own = 0`; the target used 10,000 permutations, 200 bisection copies, 1,000 forecast copies and
  20 control copies. At 0, 1 or the floor, SE comes from the pooled share
  `(hits_t + hits_own + 1) / (n_t + n_own + 2)`.
* My seeds are not the target's, so no draw is required to match bit for bit.

## Which rows decide

Every value the issue's hypothesis names: IT2a units 2,482, excess +1.02, p .0507, exact .0551; GC2a
excess +1.04, p .0614; forecast 991; control 20; distances 2 and 3 excess +2.41 and +2.08. Also the
IT2a units behind them (observed, expected) and the gates. Other README cells are checked and listed,
not deciding.

* Gates: forecast >= 970 of 1,000; control >= 18 of 20.
* Call "refuted": both gates pass and IT2a p > .05, on the exact p. My drawn p is reported with its
  Monte Carlo error `sqrt(p(1-p)/10001)`. The draw alone decides the call only if
  `|p - .05| > 2 SE`. Also reported: the chance that a fresh seed gives p <= .05 at the exact p.
* **supported** (the recount): every deciding value matches and the gates and call follow.
  **refuted**: one fails. **undecided**: a check cannot run.

## Runs and order

Python 3.10 standard library (`-B -s`), one process, below-normal priority. Two runs under
`PYTHONHASHSEED` 0 and 4, compared with `cmp`. Order: this plan; blind counts and values, pushed; then
the reviewed scripts and JSON; then `checks.csv` and `README.md`.
