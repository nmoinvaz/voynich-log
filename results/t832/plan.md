# T832 · Do page and P-line IDs match the same text?

[Issue 435](https://github.com/nmoinvaz/voynich-log/issues/435) at d948a02f.
Commit the controls before looking for alternative line matches between readings.

## Rule

* Use the T653 ZL A/B page inventory. Use T442 native tokens and T637's pooled
  GC table. Concatenate within each P locus without separators. Tokenize runs
  of letters as T632 EVA glyphs. Keep nonletter units, including numeric codes,
  as individual literals after conversion. Do not impute missing lines.
* For each comparison, a candidate ID is unique in both readings and has at
  least 15 units in both. Keep missing, duplicate and short IDs as coverage.
  Include eligible IDs on one-candidate pages in the denominator and report
  those pages as untestable for alternatives.
* Calculate the full within-page matrix of unit-cost Levenshtein distances
  divided by the longer length. Flag the nominal ZL ID only for a different
  unique reciprocal best number at most .10 away, with both runner-up margins
  at least .15, nominal distance at least .30 and at least two candidates per side.
  Report proposed links and two-way swaps separately. A flag is a lead for review.
  No reassignment. Supported if each comparison flags at most 1% of eligible IDs,
  refuted if either exceeds 1%. Show T653 kept, T654 excluded and readable-end
  subset exposure. No earlier scores.
* Before comparison reproduce T653 selection and T654 coverage from word counts
  and readability only. Check self copies, exact threshold cases, distance against
  simple edit tables, a known swap, ties, missing, duplicate and short fixtures
  and a deliberately broken check.
* Per reading, use unique eligible lines in native order for self controls.
  Each trial samples 3% of glyph slots without replacement, replacing each with
  a uniformly chosen different unit in the observed alphabet. Use the same noisy
  copy for the noise-only and planted arms. Greedily sample disjoint neighboring
  eligible pairs from shuffled within-page edges until round(.05 N / 2) pairs
  have been selected. Swap their ID assignments. Use Random(8320000 + 100r + i)
  with r = 1, 2, 3 for ZL, IT, GC and i = 1 through 20.
* Require at least 90% exact recovery among displaced IDs and at most 1% false
  flags among untouched IDs in the same trial, in at least 18/20 trials per
  reading. Require at most 1% false flags in at least 18/20 noise-only trials
  per reading. Any failure stops the audit. Replay output bytes.
