# T1510 · Recount of T1284 relative page heights

Base 201f868821c99c92c91f4ffdf17b76bd86b63fa0. I wrote neither
T1282 nor T1284. Before this plan use only #1113, the two plans and
reports, tasks.csv:1283,1285 and findings.csv:1440. Push the plan
before counting, commit toy checks before scores, then commit blind
results before opening study code or imports. Measure only.

## Deciding targets

| Reading | Paragraph pages | Lines | Herbal A | Cut | Types | Passing | Strict wins / draws |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 227 | 4130 | 95 | 19 | 47 | 0 | 0/200 |
| IT2a | 225 | 4118 | 95 | 19 | 46 | 0 | 0/200 |

Check the named rows irrespective of noisy rank. The nearest ZL
example repeats in F1439.

| Reading | Type | Pages | Occurrences | Spread | p | BH p |
|---|---|---:|---:|---:|---:|---:|
| ZL3b | qoky | 20 | 23 | .0384 | .0072 | .27 |
| ZL3b | d | 20 | 29 | .0440 | .0116 | .27 |
| ZL3b | aiin | 25 | 33 | .0526 | .0327 | .51 |
| ZL3b | r | 26 | 33 | .0546 | .0471 | .55 |
| ZL3b | shor | 25 | 37 | .0586 | .0628 | .59 |
| IT2a | qoky | 20 | 24 | .0430 | .0163 | .70 |
| IT2a | chodaiin | 19 | 20 | .0492 | .0648 | .70 |
| IT2a | r | 23 | 26 | .0518 | .0664 | .70 |
| IT2a | ol | 33 | 51 | .0640 | .1073 | .70 |
| IT2a | shol | 41 | 68 | .0644 | .1241 | .70 |

| Control | Amount | Result | BH p range | Pass mark |
|---|---|---|---|---|
| ZL3b | 20 plants, 28 pages each | 20/20 | .0023–.0024 | 16 |
| IT2a | 20 plants, 28 pages each | 20/20 | .0023–.00235 | 16 |
| Macer | 76 notices, 99 types | 3, gradus, si, uel | below .01 | 1 |

Check F1439's .0023 plant summary against the full ranges. Check the
first ZL plant's family of 48 and zero hits from the timing note.

| Reading | Pool | Pages per draw | Draws | Minimum | Mean | Maximum |
|---|---:|---:|---:|---:|---:|---:|
| ZL3b | 19 | 95 | 200 | 15 | 28.1 | 46 |
| IT2a | 19 | 95 | 200 | 13 | 24.6 | 43 |

All rows above decide except timing and shorthand text diagnostics.
Treat per-draw records and full type lists behind these summaries
as additional diagnostics after review. The decision requires
passing both control families first. Support if at least two types
pass in each reading and both beat at least 190 of 200 draws.
Refute if both have zero. Otherwise undecided. Expected T1284 call
refuted. Repeated pages are not independent evidence.

## Informational targets

| Reading | Once-only pages | Page cut | Types | Passing | Min BH |
|---|---:|---:|---:|---:|---:|
| ZL3b | 19 | 4 | 108 | 0 | .48 |
| IT2a | 19 | 4 | 106 | 0 | .13 |

Check the extra Dioscorides comparison if the cited data are present.
Its informational targets are 582 chapters, 42 eligible types, four
passing (δύναμιν, καὶ, σὺν, τε). Earlier T1282 outcomes, machine
times, process counts and exit codes are provenance only.

## Blind reconstruction

* Read DATA/ivtff/ZL3b-n.txt and DATA/ivtff/IT2a-n.txt. Read
  page I and L in header comments. Keep paragraph loci in file
  order with the documented prefixes. Remove comments, convert
  both drawing marks to separators, note paragraph starts by
  the percent tag, remove remaining tags, take first alternatives,
  retain brace contents and remove apostrophes. Split on commas
  and dots. Keep other codes inside words. A question mark rules
  a word out of the tested types but keeps its exchange slot.
* Use H/A pages and other A pages separately. Require six paragraph
  lines before dropping each first line. Use the original one-based
  paragraph line number divided by the total on that page. Keep all
  occurrences of types present on at least ceil(.2 N) distinct page
  units. Use population variance over occurrences.
* On each exchange assign the kept slots without replacement within
  each page. Keep page counts, line lengths and type multiplicities.
  Use 20000 exchanges. Count simulated variances at or below
  observed plus 1e-12. Use (hits+1)/20001. For ordered raw p apply
  the reverse cumulative minimum of m p / rank, capped at one,
  separately per family. Require adjusted p strictly below .01.
* For plant indices 0–19 select round(.3 N) pages without replacement
  and one uniform height in [.2,.9]. Replace a random token in the
  nearest retained line on each chosen page. Resolve ties by earlier
  line. Recompute the whole family. Run controls before interpretation.
* Use research/2026-11-18-opcheor-paralleles/latin/vers.tsv as data.
  Treat notices with six or more verses as pages. Drop verse one.
  Casefold, map j to i and v to u, take runs of ASCII letters.
  For the optional Greek control exclude headings, notes and nested
  chapters, use lowercase letter runs in ten-word lines and drop the
  first. For each reading draw Herbal-sized comparison sets 200 times.
  Use replacement when needed and exchange each copy separately.
* Use the published seed strings beginning with 1282, reading and
  set separated by colons. Use plant:i and draw:i for selections,
  append :perm for exchanges, with separate latin and greek streams.
  Time a first plant before the full run. A different random stream
  implementing the same within-page null is allowed for the blind
  pass. Document differences after review and use the actual draw
  counts and conventions of the reviewed code for judgment.

## Precision

Require exact deterministic counts, type names and thresholds.
Deterministic spreads must round to the last printed digit. Half
units are .5 for integers, .05 for draw means, .005 for two
decimals, .00005 at four places and .000005 at five. For other
printed precisions use half a unit of the last place.

For simulated values add four times hypot(SE_target, SE_own).
Use the actual code draw counts. For exchange p use sqrt(p(1−p)/n).
At zero, one or the plus-one floor in either run use the pooled
rate (target hits + own hits + 1)/(target n + own n + 2) for both
SEs. Use actual hits if available, else invert the most precise
rate. For BH propagate the raw SE at the minimizing rank times
m/rank, including for the observed extremes of plant BH. For a
count over plants or draw wins multiply the share SE by the number
of trials. For a draw mean use sample SD over sqrt(n). For draw
minima and maxima use the SD of the corresponding order statistic
over 2000 resamples of the draw counts with seed 1510. For gate
crossings compare the deciding p or count under the same tolerance,
report raw outcomes and flag any ambiguity. Counts of passing
types follow their individual calls. Compare plant controls with
the .80 threshold on 20 trials and Macer with at least one hit.

Check hash seeds 0–4 if order matters, report ranges and judge
distance to the range. Compare brace treatments if the committed
loader fails to reproduce the report. If only the historical
treatment fits, judge under it and show both. Recount supported
if deciding checks, controls and call agree. Refuted on a deciding
failure with a concrete case, undecided if a required check cannot
run. Use the standard library, at most two processes, niceness 10.
Require verification exit zero, mutation exit one and byte-identical
reruns.
