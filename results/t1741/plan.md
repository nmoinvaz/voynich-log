# T1741 plan: recount of T434e (F498), written before any count

Read before this plan: results/t434/summary.md, t434e.md, t434e_controls.md, t434e_controls_v1.md,
finding F498, issue #1347. No t434 script or other t434 output is opened until the blind counts are
pushed. Script: scripts/t1741_recount.py, standard library, one process, nice -n 10.

## Parse (most natural reading)

- Input: ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt (primary) and IT2a-n.txt (replication).
- Lines: loci of type P (paragraph text) on all pages. Page = folio id. A/B from $L, hand $H, quire $Q.
- Removed: inline comments <!...>, <%>, <$>. <-> is the stem gap; <~> counts as a plain word break.
- [a:b] takes a. Braces are dropped and their letters kept (also reported with them deleted).
- '.' and ',' both break words. @nnn; codes become '?'.
- Glyphs: cth, ckh, cph, cfh, ch, sh are one glyph each; every other character is one glyph.
- LS = first word of a line. LE = last word. PG = first word after a gap. PRE = last word before a
  gap. MID = words that are none of these. A word may belong to several classes.
- A word whose measured glyph (first for starts, last for ends) is '?' is left out of that measure.

## Measures

- Start score of glyph g: ln(p_LS(g) / p_MID(g)) on first glyphs, add-0.5 smoothing over the glyphs
  seen in the text. D_X = mean score over X minus mean over MID. R_start = D_PG / D_LS.
- End score: the same on last glyphs with LE for LS. R_end = D_PRE / D_LE. Delta = R_start - R_end.
- CI: 1,000 bootstrap draws of pages with replacement, scores refitted each draw, 2.5 and 97.5
  percentiles, one draw shared by all three values. A and B: the same on those pages alone.
- Controls: each PG and PRE word is replaced by a random MID word of its page (negative). On that
  base, with probability p per word, PG takes a random LS word and PRE a random LE word of the same
  page: positive PG 0 / PRE .5, symmetric .5 / .5, asymmetric .6 / .1. Version 1 takes LS and LE
  words from other pages.
- Pours: the words of the Naibbe ciphertext (archive controls/generated) and of Timm's generated
  text, in order from a random start and cycling, fill each Voynich line greedily to its width in
  characters (words plus spaces). A gap falls after the poured word that reaches the width of the
  text before the Voynich gap. D_PRE uses the Voynich's end scores; CI by page bootstrap.

## Tolerances

- Line and token counts, Voynich R and Delta point values: exact to the last printed digit.
- Draw-based values: |target - mine| <= 4 sqrt(SE_t^2 + SE_o^2) + half the last printed digit.
  - Bootstrap CI end, 1,000 draws: SE = 0.0845 * (hi - lo) / 3.92, each run from its own CI.
  - Planted or poured point value: SE = sd over 200 swap seeds (pour starts), same for both runs.
  - CI end of a planted or poured row: SE = sqrt(sd_200^2 + (0.0845 (hi - lo)/3.92)^2), where sd_200
    is the sd of the point value.
  - No p or share at 0, 1 or a floor occurs in the target.
- Summary's two-decimal values: same rule with half digit .005; counts "48-57" exact.
- Draw counts are the report's 1,000; after reading the code, the counts it ran are used for SE.

## Deciding rows and rule

Deciding: all counts; Voynich all, A and B rows of t434e.md (both editions); F498's numbers; the
negative, positive, symmetric, asymmetric, Naibbe and Timm rows of the final controls; the gates
(symmetric Delta CI includes 0, asymmetric Delta CI above 0); version 1's IT2a symmetric row, which
F498 names as its failure. Compared only: the other version 1 rows, and the exploratory hand 2 and
quire M values in summary.md.

Call of the target: asymmetric if the controls pass and Delta's CI is above 0 in both editions.
Verdict: supported if every deciding value matches and gates and call follow; refuted if one fails,
with the case; undecided if a check cannot run. Where this plan's reading and T434e's code differ,
the step goes to unstated.csv and judgment uses the code's convention. The positive control is
reported before the Voynich rows. Two runs, and hash seeds 0 to 4, must be byte-identical.
