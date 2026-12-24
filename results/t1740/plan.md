# T1740 plan: recount of T434c

Fixed before any count. Sources read: results/t434/summary.md, t434c.md, t434c_controls.md, finding F496,
the T434 row of tasks.csv. No t434 script or other t434 output is opened before the blind pass is pushed.
Seen before this plan: all target values in those files.

## Parse (IVTFF, ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt and IT2a-n.txt)
1. Page = `<fNN>` header; `$L` gives A or B. Loci = `<page.n,xTt>` lines.
2. Paragraph loci: locus type starting P. Label loci: type starting L. Other types are not used.
3. Remove `<!...>` comments, `<%>`, `<$>`. `<->` is a plant-stem gap. `<~>` is a plain word break.
4. `[a:b]` takes a. `{...}` keeps its letters. Apostrophes are removed. Lowercase everything.
5. Words split on `.` and `,`. A word with any character outside a-z is dropped (`?`, `@nnn;`).
6. First glyph: one of cth ckh cph cfh ch sh, else the first letter.

## Classes (paragraph loci)
- LS: first word of a line, excluding the first line of a paragraph (the report's LS glyph row has almost no p,
  so paragraph openings are not in it). A paragraph starts at a `<%>` line.
- PG: first word after each `<->`.
- MID: every word that is neither first on its line nor first after a gap (paragraph first lines included).
- Positions are taken before dropping unreadable words: a dropped first word does not promote the next one.
- Stem pages: pages with at least one PG word.

## Score
- Pages with paragraph loci are split in two halves by file order (even and odd index).
- s(g) = log P_LS(g)/P_MID(g), both estimated on the other half, add 0.5 per glyph over the observed glyph set.
- Per stem page: d_PG = mean s(PG) - mean s(MID); d_LS = mean s(LS) - mean s(MID). Pages lacking any of the
  three classes are left out. D_PG and D_LS are means of these, both weighted by the page's PG count.
  R = D_PG/D_LS.
- CI: 1,000 bootstraps of stem pages, s fixed, percentiles 2.5 and 97.5.
- A and B: the same s, stem pages of that language.
- Header token counts: all LS, PG, MID words in paragraph loci. Also printed for stem pages only.
- Glyph shares: all LS, PG, MID words (table rows), labels for the label row. Also PG-count-weighted page shares.
- Labels: s_lab = log P_label/P_MID, other half. Post-stem and line-start shifts as D_PG, D_LS with s_lab.
  Labels' own shift = mean s_lab(label words) - mean s_lab(MID words), pooled. R_lab = post-stem / own.

## Controls
- Positive: a random half of PG words replaced by a random LS word of the same page.
- Negative: every PG word replaced by a random MID word of the same page.
- Naibbe (voynich-research voynich_20261028/controls/generated/naibbe_ciphertext.txt) and Timm
  (dl/timm_gen/repo/executable/generate/generated_text.txt, header lines skipped): words poured in file order
  into the stem pages' line and gap positions, cycling if short; D_PG, D_LS, CI with the Voynich's s.
- Own lines (descriptive): D_LS = mean s(first word of each generator line) - mean s(other words), ZL s
  estimated on all paragraph pages.

## Exploratory (compared, not deciding)
- R given the rest of the word: for PG and LS words use s(g) - mean s of MID words (whole text) sharing the
  same rest; words whose rest never occurs in MID are skipped; then D_PG, D_LS, R as above.
- Summary statements on d, y, s, q, t, k, o shares and on gallows and ok-/ot- shares.

## Tolerances
- Token and page counts, D_PG, D_LS, R point values of the Voynich, glyph shares, label values: match to the
  last printed digit.
- Draw-based (every CI end; positive and negative control D_PG and R; any shuffle-dependent value):
  |target - recount| <= 4*sqrt(SE_target^2 + SE_own^2) + half the last printed digit. SE is the SD of that
  value over 20 seeds of my run (swaps and bootstrap redrawn); SE_target = SE_own at 1,000 bootstraps, and is
  rescaled by the square root of the draw ratio if the target code turns out to use another count.
- Naibbe and Timm D_PG and D_LS are deterministic: exact to the last printed digit under the reviewed code's
  pouring convention.
- A step left open by T434c is judged under the reviewed code's convention, read only after the blind pass is
  pushed, and listed in unstated.csv.

## Deciding rows and verdict
- Deciding: for ZL and IT2a, the LS/PG/MID and page counts; D_PG, D_LS, R and CI ends for positive control,
  negative control, Naibbe, Timm, Voynich all/A/B; the glyph table; the two control gates; the call.
- Gate (natural reading): positive control D_PG CI above 0; negative, Naibbe and Timm D_PG CI include 0.
- Call: supported if both gates pass and the Voynich R CI is above 0 in ZL and IT2a.
- Verdict of this recount: supported if every deciding value matches and the gates and call follow; refuted if
  one fails, with the concrete case; undecided if a check cannot run. Abstain (undecided) if a data file is
  missing or the reviewed convention cannot be determined from the code.
