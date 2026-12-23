# T1132 · Independent recount of T883's two fRos call changes

Written before any count. Reads only the plan.md, README.md and stored result files of T883, T784
and T856 (and T841's plan, gate.csv, paragraphs.csv, which T856 reviews), plus `dl/ivtff/ZL3b-n.txt`.
Python standard library only. No reviewed script is read or imported until the counts in
`counts_blind.csv` are written. Checkout: main a2d9e741. The solver is not used (`git log -1 --format=%h -- solver`
is recorded in README.md for completeness).

## Hypothesis

T883's two decision changes follow from the stated parse rules:

* T784: adjacent equal-length paragraph pairs in ZL3b go from 43/251 to 44/254 when fRos is admitted.
  44 exceeds the stored page-held cutoff 43.45 and 43 does not. The call goes from "page scale" to "untestable".
* T856 C1: short paragraphs go from 452 to 456 (T841's gate row for ZL3b stores 452).

## What favors it over the strongest alternative

The strongest alternative is that the numbers come from a loader convention that the plans do not state
(page-name test, locus type, paragraph splitting, markup stripping) and that a literal reading of the plans
gives other counts. An independent rebuild that lands on 251/43, 254/44, 452 and 456 from the stated rules
alone, with each unstated step listed, favors the stated-rule reading. A match cannot exclude an error
shared through the prose rules.

## Rebuild (blind, from the plans)

Page filter, "without fRos": folio names of the form `f<digits>[rv]<digits>?`. "With fRos": that set plus `fRos`.
(Alternative literal reading, header-only: every page with a header, which admits fRos. Reported as a row,
not used for the main counts.)

Lines: loci whose type letter after the indicator is `P` (any subtype), in file order. One locus is one line.
Paragraphs (T794 explicit): a new paragraph at a page change, at a line containing `<%>`, and at the line after one
containing `<$>`. Comment lines (`#`) are skipped. Lines continued by `+`, `*`, `=` indicators are separate loci/lines.

T784 (plan.md of T784):
* Pages used: `$H` in 1..5, `$L` in A or B, `$Q` not T, at least 2 paragraphs. Size is the line count.
* Pair: two adjacent paragraphs on a page. Statistic: pairs with equal line counts (lag 1). Also lag 2 count.
* Strata `$H x $L x $I`; base 2 bin is total paragraph lines of the page // 3. Pools and pages alone are
  counted and compared with T784's stored counts_ZL3b.json (11 and 34 pools; 2 and 10 alone).
* Cutoff: `cells.pooled.base2.bar` read from `results/t784/score_ZL3b.json` (43.45); base 1 bar 37.5; hand bars from the same file.
* Call function applied in T784's stated order with the stored bars and gates, for the original and the fRos sample.
  Hand cells are `1/A` and `2/B`. fRos is hand 4 and belongs to neither.
* Exact null means: for a pool of N paragraph sizes with counts c_k, each pair of distinct slots is equal with
  probability sum c_k(c_k-1)/(N(N-1)). Sum over adjacent pairs in the pool. Compared with the stored 20-draw null means
  (30.9 base 1, 37.95 base 2) as a check. The stored cutoffs are 20-draw percentiles, so the call depends on
  Monte Carlo draws. Exploratory: 20,000 own draws (random.Random(1132)) of the base 2 pooled count for each sample,
  95th percentile, to say whether 44 clears a converged cutoff. Labeled exploratory, never used for the verdict.

T856 C1 (plans of T856 and T841):
* Pages with `$L` A or B (T832 map), same page filter as above, `P` loci, same paragraph splitter.
* Drop first and last line. Interior line is empty if stripping `<...>`, `.`, `,` and `{` `}` leaves no units
  (`[a:b]` keeps `a`; `@N;` is one unit). Keep if at least 4 interior lines and none empty.
* Count: short (fewer than 4 interior lines), empty (interior line with no units, among paragraphs with at least 4), retained,
  pairs (sum of interior - 1 over retained). Stored: 452 short, 0 empty, 258 retained, 1628 edges.
* Also list all fRos P paragraphs with line counts.

## Controls (run first, output kept)

* Synthetic IVTFF toy with known paragraphs, pairs, equal counts and short counts: exact counts must match.
* Mutants that must change the real count: ignore `<$>`; drop the `$Q` filter; count only the first of each pair
  of paragraphs; split without page change.
* Positive control on the real file: without fRos the recount must give 251, 43, 258, 452, 1628 before the fRos rows are read.
  If it fails, the with-fRos rows are not scored as a check and the verdict is control-failed or undecided.

## Decision rule

* supported: every count exact (43/251, 44/254, 452, 456, cutoff 43.45, and the call change page scale to untestable
  under T784's call function).
* refuted: one fails under the reviewed code's convention for unstated steps, with a concrete case as file:line.
* undecided: a check cannot run.
* Unstated steps are listed in the README table. They are plan defects, not failing checks. After the blind counts are
  written, the reviewed scripts are read only to take their convention for unstated steps. Any change from the blind
  convention is labeled, and both counts are kept.
