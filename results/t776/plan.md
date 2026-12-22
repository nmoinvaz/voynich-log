# T776 plan (issue #379, exploratory)

Written and committed before any gate and before any observed D. Nothing below reads an observed s value; the count phase
reads units and word counts only.

## Question

Deleting the first `ch` or `sh` of a line-initial word leaves an ordinary word more often than mid-line (T379), partly through
length. If the scribe writes an ordinary word and adds the stroke, the rest R is drawn at its own mid-line frequency. If `chR` is
written as a whole word, R's frequency should match that of mid-line words with the same whole-word frequency.

## Rule (the issue's, unchanged)

* Readings: ZL3b-n and IT2a-n decide, A and B pooled. GC2a (rendered through T442's pooled EVA table, as T637) is a beside.
* Loader: T328 `lines`, as T379. Line-initial unit: first word of a line that does not start a paragraph, first glyph `ch` or
  `sh`, nonempty rest R. Mid-line pool: words that are not first or last in the line, have no drawing gap on either side, first
  glyph `ch` or `sh`, nonempty R. Words are glyph tuples, so `ch` and `sh` are one glyph.
* f(x) = count of word x among mid-line words (T379's `mid` counter, words 2 to n-1 of every line) on pages other than the
  unit's own page. s = log(1 + f(R)).
* Strata: prefix (ch, sh) x length of chR in glyphs (2, 3, 4, 5, 6+) x bin of f(chR) (0, 1, 2-4, 5-19, 20+).
* D = mean over strata of (mean s at line start - mean s mid-line), weighted by the stratum's line-start units. A stratum counts
  when it holds at least 2 line-start and 5 mid-line units (set from the counts below, before any D).
* Interval: 2,000 page bootstraps, one resampling matrix per reading and section, `numpy.random.default_rng(776)`; strata
  inclusion is rechecked per resample. Percentiles 2.5 and 97.5.
* Per-reading call: `prefix` if the interval lies above 0, `lexical` if it holds 0, `below` if it lies under 0 (reported as mixed),
  and `untestable` if a gate fails. Overall: `prefix` if both ZL3b and IT2a are prefix, `lexical` if both are lexical, `untestable`
  if either reading is untestable, else `mixed`.
* Gates, 20 copies each, on A+B pooled units, 16 of 20 each, committed before any observed D:
  * (a) Prefix plant: each line-start unit becomes prefix + R, R a mid-line token (any word from positions 2 to n-1) of glyph length
    len-1 drawn uniformly (so by f(R)) from other pages. The copy must be called `prefix` at least 16 times.
  * (b) Lexical plant: each unit becomes a whole mid-line ch/sh word of the same prefix and length drawn uniformly from other pages
    (so by f(w)). The copy must be called `lexical` at least 16 times and `prefix` at most 4 times.
  * A unit with no candidate of its length stays as it is (counted as `kept`).
  * Copies use `default_rng(776*1000 + i)` for the prefix plant and `776*1000 + 100 + i` for the lexical plant. The gate does not
    read any observed s.
* Beside, labeled: GC2a with its own gates; A against B (post hoc, no gate); T379's 0/1 "rest is a mid-line word" on the same strata
  (post hoc). Sections use their own page resamples (seed 777 for A, 778 for B).
* GC2a: lines whose first token holds an unreadable symbol are dropped (T637 dropped such openers too); other unreadable tokens
  vanish, as in T442's loader.

Fixture (`scripts/t776_prefix.py fixture`): hand-built corpus for leave-page-out counts, strata keys, the statistic and the call and gate
thresholds; brute-force D; a point interval for equal pages; synthetic corpora where line starts are prefix + ordinary word or whole
words (the first must be called prefix, the second lexical); both plants. Mutations lowgate, nostrat, nolen, noleave, dflip, gateb and
swapplant each fail it (logs `fixture_--mutate=*.log`).

## Counts (no s values)

Units: T379's counts reproduce here (ZL3b 320 line-start units, IT2a 311, GC2a 302). Strata inclusion keeps 316, 307 and 297 of them.

Per stratum, line-start / mid-line units, A+B pooled (ZL3b and IT2a; GC2a in tables.md):

Most line-start units sit in the f(chR) 20+ bin (short, common words), so the statistic leans on those strata and on the rarer
f = 0 strata at lengths 5 and 6+. The gates show whether that is enough power.
