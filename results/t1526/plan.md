# T1526 plan: recount of T496 (hands inside Currier B)

Written before any count.

## Read so far

`results/t496/plan.md`, `results/t496/control.json`, `results/t465/plan.md`, the first 1,500
bytes of `results/t465/t465.json`, F585 and the T465, T496 and T1526 rows. No T496 or T465 script
and no T496 log has been opened.

Earlier sessions of this runner read shared loaders (`vx.py` among them). The runner's notes say of
`vx.lines`: `f<number>` pages only, words with a non-letter dropped, and `{...}` deleted before
T796 and kept after. The choices below were made knowing that.

The issue names surface-laptop-4 and Python 3.10. This run is on a Mac mini with
`python3.14 -I -B`, one process, `nice -n 10`.

## Data

`dl/ivtff/ZL3b-n.txt`, sha256 `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`,
the hash T496's plan gives (`bf5b6d4a...ccafc`). The script stops on any other.

## Parse steps

1. A page header `<fX> <! ... >` gives `$I` (section), `$Q` (quire), `$L` (language), `$H` (hand).
2. Paragraph text = locus lines whose type starts with `P`.
3. In a line: drop `<...>` tags and comments, with `<->` and `<~>` read as word breaks. `[a:b]`
   reads as `a`. `{xyz}` keeps its letters. `.` and `,` split words.
4. A word with any character outside `a-z` is dropped.
5. Glyphs: `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh` are one glyph each, longest first; every other
   letter is one glyph.
6. A page counts if it has `$L=B` and at least one paragraph word. The design is the pages with
   `$I=H` and `$H` in 2, 3, 5.

Side readings, reported and not deciding: `{...}` deleted with its letters; every EVA letter as one
glyph.

## What is computed

- Page counts by section, hand and quire.
- Per page, rate of `o` and `a` (count / glyphs). Spread = sample standard deviation (n-1) of the
  page rates over the 32 pages. The population sd is reported beside it.
- **T-freq**: S = t_o^2 + t_a^2, Welch t of hand-2 pages against the other 12.
- **T-bigram**: page glyph bigram shares, word edges included. Jensen-Shannon divergence for every
  page pair. Mean between groups minus the average of the two within-group means. One-sided.
- **Null**: 20,000 random choices of 12 pages out of 32. p = (1 + #null >= obs) / 20,001, with
  ties counted within 1e-12.
- **Planted control**: draws 0 to 19. Draw i picks 12 pages at random; the same pages serve every
  strength. In them each `o` becomes `a` with probability f, for f = 0, 1, 2, 5, 10, 20%.
  Detected = min(p_freq, p_bigram) < .005. Also counted: each test at p < .01, and min p < .05.
- Negative control: the f = 0 draws. Passes with at most 1 at p < .005 and at most 2 at p < .05.
  Positive control passes with at least 16 of 20 detected at f = 5%.
- Seeds are strings passed to `random.Random`. Nothing iterates a set, so hash seeds cannot matter.
- The Voynich hand labels are not scored: T496 did not score them.

The T1526 row says "detected at p < .01". T496's plan sets detection at min p < .005
(Bonferroni over two tests), and its `detected_rule` field holds 0, 0, 0, 0, 0, 13. The plan's
threshold is used.

## Tolerances

- Page counts and facts about which hands sit where: exact.
- Spreads .022 and .029: the recount rounds to the same three decimals.
- Detection counts k of n = 20 draws: |k_own - k_T496| <= 4 * sqrt(SE_target^2 + SE_own^2) * 20 + 0.5.
  SE = sqrt(s(1-s)/20), s = k/20. Where either share is 0 or 1, both SEs use
  pbar = (hits_target + hits_own + 1)/42. For 0 against 0 the limit is 4.4 draws. For 13 against
  13 it is 12.6 draws, so this row is weak; both counts and their difference are shown.
- n is read from T496's code after the counts are committed, and the limits recomputed if it is not 20.

## Deciding rows

1. 32 herbal B pages; hand 2: 20; hands 3 and 5: 12.
2. Spreads of `o` and `a`: .022, .029.
3. Detected at 0, 1, 2, 5, 10, 20%: 0, 0, 0, 0, 0, 13.
4. Negative control: 0 of 20, passes.
5. Positive control fails (under 16 of 20 at 5%).
6. Only the herbal section holds two B hands; hand 3 herbal B pages are all in quire Q.
7. Call: control-failed.

Reported and not deciding: the other fields of `control.json` (per-test counts at p < .01, min p
under .05, median p), and the page-count table in T496's plan. Single-draw p values are not
compared, since the draws differ.

## Decision rule

**supported** if every deciding row matches and the control outcomes and the call follow;
**refuted** if one fails, with the case; **undecided** if a check cannot run.

Where T496's code takes a step this plan leaves open, its convention is listed in `unstated.csv`
and the numbers are judged under it, after the counts above are committed and pushed.
