# T1257 plan: independent recount of T660

Issue #860. Written before any count. Attempts no decoding of the manuscript.

## Inputs

- `dl/ivtff`: GC2a-n (sha256 b09570cb...096f), ZL3b-n (bf5b6d4a...cafc), IT2a-n (7f27a8b0...6fb5).
- `results/t442/t442b_tables.json`, pooled GC table (data only).
- Python 3.10.0 standard library, one process, below-normal priority. No solver is used.

## Read before this plan

- T660's `plan.md`, `t660.md`, `adapter_controls.md`, issue #269 with its comments, and the F739 row.
  `results/t660` has no README. No T660 script, JSON or log.
- Beyond the issue's list, because T660's files do not define the roles, pools or reader: the plans of T636, T637,
  T442, T632 and T635, `results/t636/tables.md`, the GC table's JSON, and the F714, F715 and F1180 rows.
- My own `scripts/t1197_recount.py` (recount of T637) and my notes on T637 and T651. They hold conventions fitted to
  the reviewed T632 and T637 readers, so the reader here is informed, not blind. T636's role code is unseen.

## Method

- Reader: P lines of `f<n>r/v` pages in file order with `$L` A or B. A paragraph starts at `<%>`, an `@` locator or
  the page's first P line. Strip `<!..>`, split at `<->`, join at `<~>`, drop other tags, take the first of `[a:b]`,
  keep brace contents, split words at `.` and `,`.
- Readable word: ZL and IT2a `[a-z]+`. GC rendered unit by unit (`@nnn;` or one character) with the pooled table;
  unreadable if any unit is unmapped or maps to `?`.
- A line with no readable word is dropped, and its paragraph start with it. Paragraphs are runs of kept lines, cut at
  page changes and starts.
- Gallows line: first glyph of the first readable word in k t p f ckh cth cph cfh (`ch`, `sh` and benched gallows are
  one glyph).
- Pairs: consecutive kept lines of a page. Within if the lower line is not its paragraph's first, across otherwise.
- Roles in this order: only, first, last, second, middle.
- Pools: type = section, `$I`, role. Page = page, role. Whole lines are exchanged within a pool.
- E: for each pair, (g1/n1)(g2/n2) for two pools, g(g-1)/(n(n-1)) for one. Exact fractions.
- Draws: a random g of each pool's n positions get a gallows line. O is the number of pairs with both ends gallows.

## Unit of comparison

- Exact (must match as printed): line-pairs, O, E (3 places), O/E (3 places), for every row of the type and page pool
  tables, including E of the withheld rows. Also the text-size table (lines, paragraphs, gallows-opening lines),
  `movable` percentages, and the adapter counts (.918 of 19,719; .914 of 18,299; 36,663 tokens, 685 lost).
- Draw-based: the 18 printed p values (A within, B within, B across; type and page pool; three readings). `t660.md`
  prints no percentile or null mean.
- Not rebuilt: the planted-shortage calibrations and T636's reproduction rows. The rule does not list them.

## Draws and tolerance

- 40,000 draws per reading, section and pool, in 20 batches of 2,000, seeds `t1257:reading:section:pool:batch`.
- q = share of the 40,000 draws with O at or below the observed O.
- T660's p is (1 + hits)/2001 over 2,000 draws. Its expected value is c = (1 + 2000q)/2001 and its Monte Carlo
  standard error s = sqrt(2000 q (1-q))/2001.
- A printed p matches if |p - c| <= 3s. Tested exactly as (p - c)^2 <= 9 s^2 in fractions, with p as printed.
- The first batch is reported as my own 2,000-draw p. It decides nothing.
- If q is 0, s is 0 and the row is judged |p - 1/2001| <= 0.000005.

## Verdict

- supported: every exact value matches and all 18 p values are within tolerance, under this reading or under a
  convention taken from the reviewed code and listed in the unstated-steps table.
- refuted: one still fails under the reviewed code's convention, shown with its case.
- undecided: a check cannot run.
- The issue's hypothesis says A within has 10 observed "in all three readings". `t660.md` prints 11 for IT2a, and
  F1180 already records that wording error. Numbers are judged against `t660.md`; the clause is reported apart.

## Order

1. Push this plan.
2. Blind pass with the method above, two runs, byte-identical. Commit and push.
3. Only then read T660's, T636's and the reader scripts. Adopt their convention for each unstated step, measure the
   effect of each with a toggle, and rerun twice.
4. `checks.csv` (every failing case as file:line), `unstated.csv`, `README.md`.
