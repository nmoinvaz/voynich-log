# T1533 plan: recount of T913

Committed before any count. Question: does a rare word's common look-alike (one edit away) sit
k lines above it more often than k lines below? Only the gate of T913 is recounted. The
manuscript's A on the unshuffled Voynich lines is not computed.

Read before this plan: the issue, results/t913/ (README, plan, gate.csv, verdict.csv, hits.csv),
the T913, T172 and T1533 rows, F997, F174, results/t170_176.md, and only the quoted docstrings of
the t913 and t170_176 scripts.

## Parse

- Data: dl/ivtff/ZL3b-n.txt and IT2a-n.txt. Loci of type P (second character of the locus code),
  every page including fRos, file order. Page = the locus id before the dot.
- Remove `<!...>`. A line holding `<%>` is paragraph-first.
- Split at `.`, `,`, `<->`, `<~>`. Remove other `<...>` tags. `[a:b]` takes a. Braces are removed,
  letters kept (T913 plan's wording).
- Units: `cth ckh cph cfh ch sh` are one unit each, `@nnn;` is one unit, every other character one.
  A word holding `?` is dropped. Empty words are dropped. A line with no words keeps its position.
- Timm: dl/timm_gen/repo/executable/generate/generated_text.txt, `#` lines skipped, pages of 29
  lines, no first lines.

## Counts

- Types over all P words. Rare <= 5 uses, common >= 6. Look-alike: edit distance exactly 1 in units.
- Targets: rare tokens on non-first lines. Offset k = 1..10 counts if lines j-k and j+k both exist
  and neither is first. Hits are common tokens there that are look-alikes; denominators are all
  common tokens there. A = (ra - rb) / ((ra + rb) / 2), pooled over tokens and offsets.
- p: swap above and below per page at random, 100,000 draws, (1 + draws >= A) / 100,001. The
  reversed p counts draws <= A. se: sd of A over 10,000 resamples of pages (all pages with P lines).
- Copy: permute each page's non-first lines among their own positions.
- Plant: draw a rare token that has a look-alike and an offset 1..10; redraw if the offset does not
  count or no common word k lines above is a non-look-alike. Replace one such word, chosen
  uniformly, with a look-alike drawn by file frequency. Types are not recounted.
- Plant number: mean A over 100 calibration copies nearest .09, per reading.
- 500 unplanted and 500 planted copies per reading. supported: A > 0, p <= .01, A >= .045.
  reversed: A < 0, reversed p <= .01. refuted: A + 1.645 se < .045.
- Latin, Italian and Naibbe rows are taken as printed, not rebuilt. Timm is rebuilt.
- Draw counts above are T913's plan's. After the counts are committed, use what T913's code ran.
- Runtime: one copy is timed first; 100 copies with scaled se only if 500 would pass 2 hours.
- Seeds: random.Random strings starting `t1533:`. No result may depend on set order; if one does,
  run with PYTHONHASHSEED 0..4.

## Tolerances

- Type, token and pair counts on unshuffled text (rare and common tokens, Timm hits): exact.
- A on a fixed text (Timm): equal at the printed digits.
- Count of copies out of 500: share SE sqrt(q(1-q)/500) from each run (the same n for T913);
  if a share is 0 or 1 in either run, both SEs from the pooled qbar = (hT + hO + 1)/(1002).
  Tolerance 4 * sqrt(SE_T^2 + SE_O^2) * 500 + 0.5.
- Mean A, mean se and mean hits over 500 copies: SE_T = SE_O = own sd over copies / sqrt(500).
  Tolerance 4 * sqrt(2) * SE + half the last printed digit.
- Timm se: SE = se / sqrt(2 * 10,000) each side. Timm p: sqrt(q(1-q)/100,000) each side.
  Same 4-SE form plus half the last digit.

## Deciding rows

Rare and common tokens (ZL3b README; IT2a rare), Timm rare, hits, A, se, p; for each reading the
five gate counts, planted mean A and se, mean hits on copies; each gate bar's pass or fail; the
call (control-failed). Printed values are those of README.md and F997; hits from hits.csv. Not
deciding: plant number (calibrated by draw), unplanted mean A, remarks on the pilot and the filing.

## Decision

supported: every deciding value matches and the gate outcome and call follow. refuted: a deciding
value fails under the reviewed loader and conventions, with the failing case. undecided: a check
cannot run.
