# T833 · Do lines of glyph disagreement cluster down the page?

[Issue 436](https://github.com/nmoinvaz/voynich-log/issues/436) at d948a02f.
Commit the gate and toy before computing any observed adjacency count.

* Use T798 numbered P loci and complete native glyph streams. Ignore spaces.
  The inventory is matched nonempty lines. Pair neighbors only if consecutive
  in the original P sequences on the same page in both files in the same order.
  Never bridge omissions. Pool all qualifying pages. Show ZL A and B separately.
* A flag means the glyph streams differ. Before scoring, keep only counts of
  flags by page and ZL native glyph length in bins 1–10, 11–20 and so on.
  Reproduce the T798 inventory, matched and identical totals. Exhaust a small
  null by permutation with ties, an omitted line and a page break. Check a
  deliberately broken implementation.
* S counts adjacent pairs with both flags set. Shuffle flags independently
  within each stratum, preserving counts and keeping fixed strata. Count lines
  in strata with both flag values as mobile. Include ties in the upper tail.
* Generate 100 negatives with independent standard normal scores and 100 plants
  with stationary normal scores within each contiguous run. Start with a fresh
  standard normal and use correlation .35 at each step. Assign each stratum's
  fixed flag count to its highest scores. Use NumPy PCG64 with SeedSequence
  [833, arm, trial, purpose], arms 1 negative and 2 planted, trials 1–100,
  purposes 1 scores and 2 shuffles. Test each with 999 shuffles at .05.
  Require at least 80 detections and at most 10 negative calls. Otherwise
  stop as untestable.
* After a pass use 9,999 shuffles, arm 3, trial 0, purpose 2. Use the same draws
  for pooled and section rows and for the T832 sensitivity. In the latter drop
  only edges touching a flagged nominal ZL ID in either comparison. Keep the
  line inventory and strata fixed. No bridging. If T832 cannot run, mark this
  arm unavailable. Report S, null mean, excess and (1 + # null >= S) / 10,000.
  Pooled p <= .05 supports clustering, otherwise refuted at the gated size.
  The other rows are descriptive. No inference about cause or independence.
  Require byte-identical replay.
