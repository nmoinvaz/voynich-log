# T1489 plan: recount of T253 (written before any count)

Hypothesis: T253's page keyword counts and permutation means (F253) and its page-style values (F254)
follow from the stated rule when recomputed independently.

Favors: every deciding value below matches under the stated tolerance, and the control outcomes
(Timm excess above Voynich in both layouts; call "not content-like") follow.
Refutes: one deciding value fails with a concrete case. Undecided: a check cannot run.

## Inputs read before counting
results/t253.md, results/t253_control.md, T253 row, F253, F254. Nothing else from T253.
t253_pages.py and its imports (including t459_hands.py) are not read or imported before the blind
counts are written to blind.txt. The solver is not used (git log -1 --format=%h -- solver: 1d3664a8; unused).

## Deciding rows
1. Page counts: 196 pages >= 30 words, A 114, B 82. Exact.
2. Page keyword counts, 6 texts (Voynich A/B, Pliny A/B sizes, Timm A/B sizes) and the Timm page
   counts (112, 52), Pliny page counts (114, 82). Exact.
3. Permutation mean of keywords for the same 6 texts. Draw-based.
4. Excess (count / mean) for the 6 texts, and the calls ("not content-like" in A and B).
   German hybrid rows are taken as printed, used only in the call.
5. Verdict logic: Voynich excess >= 1.5 in both layouts but Timm excess is larger -> not content-like.

## Exploratory rows (checked, do not decide)
Median overdispersion by text (Voynich A 3.2, B 5.8; Pliny 1.1, 1.4; Timm 3.2, 5.0), glyph e
(12.5, residual 9.5, language 29%, hand 27%, section 39%, quire 56%), most variable features,
median 4.4 / 3.3 over pooled pages.

## Tolerances (fixed now)
- Exact counts: equal to the last printed digit.
- Draw-based value: |own - target| <= 4*sqrt(SE_t^2 + SE_o^2) + half the last printed digit.
  SE_o = sd of the draw values / sqrt(own draws). SE_t = SE_o * sqrt(own draws / 20) for the
  keyword means (T253 states 20 permutations) and sqrt(own blocks / 1) based on 50-permutation
  blocks for overdispersion (own: 8 blocks of 50 = 400 permutations; SE_t = block sd).
- Excess: count / mean; judged through the mean (count exact), and the printed 2-decimal value must
  be within 4*SE of the excess + 0.005.
- Overdispersion medians: block sd across 8 blocks of 50 permutations; same formula.
- Set/dict order: all iteration sorted; Random seeded by string; hash seeds 0 to 4 are run and
  the outputs compared.

## Unstated steps (blind choices, to be compared to the reviewed code afterward)
Page unit = folio header; words = paragraph-type lines (locus code P*) only; markup cleaned with
[a:b] -> a, {..} kept letters as in the committed convention, commas and drawing gaps as separators;
glyph units cth ckh cph cfh ch sh; page order = file order; Timm and Pliny cut sequentially from
the start into Voynich page sizes of that language; permutations within language across pages
keep page sizes; features are per-word numeric values, page value = mean, weight = words;
explained share = 1 - within-group weighted SS / total weighted SS, groups from $L, $H, $I, $Q.
Variants that decide a count are run and listed; the variant that reproduces the printed counts
is named as the convention the reviewed report implies.

## Order of work (added after the runs, for the record)
1. plan.md written. 2. Blind pass (scripts/t1489_load.py, t1489_keywords.py, t1489_style.py) written and
run with only the T253 report values to compare against; outputs blind_keywords.txt and
blind_style.txt, hashes in blind.sha256, identical at hash seeds 0 and 1. 3. Only then t253_pages.py,
t253_control.py and the loaders they use were read. 4. Final pass (t1489_conv.py, t1489_final.py)
with the reviewed code's conventions, own draws (keyword means 400, pooled table 8 x 50,
text medians 20 x 20), at hash seeds 0 and 3, byte-identical. 5. t1489_checks.py writes checks.csv.
The glyph e versus glyph d comparison (topfeat.txt) was added after the first checks and is exploratory.
