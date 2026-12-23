# T1061 · Recount the whole-page spacing comparison

[Assignment](https://github.com/nmoinvaz/voynich-log/issues/664) ·
[T746 plan](../t746/plan.md) · [Original results](../t746/README.md)

T746 and its parent T740 were other runners' studies. I wrote T727 and
T735 and inspected the earlier loader chain for T1053. Use my T1053 reader
with roles retained. Rebuild the paired analysis in standard-library Python.
No imports of reviewed scripts. Record undeclared choices in the report.

| Reading | Raised hits | Plain hits | Final marks | Middle marks | Final ratio | Middle ratio | Difference | Low | High |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| ZL | 16 | 0 | 90 | 1,438 | 1.447 | 1.078 | .369 | .070 | .669 |
| GC | 17 | 0 | 133 | 1,190 | 1.434 | 1.107 | .327 | .095 | .593 |

Supported on exact counts, all ratios, differences and difference
endpoints within .0005, and the final-specific decision. Refuted on a miss.
Undecided if a check cannot run. T746 remains exploratory.

## Order and gates

* Commit fixtures for all roles, a median tie, enumerated expectation and
  an exact two-page paired interval. A mutation swaps middle page identities.
* Check the published long-final inventories first. Sort pages by name.
  Set the random seed to 746 per reading. For 20 raised copies, place the
  page marks among all usable gaps without replacement. Allocate final
  then middle slots first. Raise unmarked long-final gaps independently
  with probability .3 r / (1 − r), capped at one, where r is the page
  rate. A full page has no unmarked gaps. Recompute expectations.
  Then run 20 copies with zero increase on the same random stream.
  Require at least 16 detections in each raised arm. Commit gates before
  real comparisons and stop before scoring on a miss.
* Use the reading's own paragraph roles in the ZL P-key frame. Single-line
  paragraphs and short lines stay in the page totals. Long means at or
  above the median word count among lines with usable gaps on that page.
  The expected group count is the sum of page marks times group gap share.
  Divide summed marks by summed expectation in each group.
* Bootstrap 2,000 page samples with replacement using Random(746) afresh
  per copy and reading. Use identical page indices for both groups.
  Drop undefined draws, then interpolate at 2.5% and 97.5%. A positive
  lower endpoint detects a planted difference. Both real intervals above
  zero give final-specific. Both covering zero with both middle ratios'
  lower endpoints above one give length-general. Otherwise mixed.
  No secondary section or position analyses.
