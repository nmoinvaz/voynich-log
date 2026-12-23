# T1492 plan: independent recount of T279 (per-feature page overdispersion)

Written before any count. Nothing is committed from this sprite (no credentials); the plan file
and its sha256 (plan.sha256) stand in for the commit.

## Hypothesis
T279's values (F281) follow from T279's stated rule: over T253's 55 features, words permuted
across pages (20 reps), the share of features with overdispersion above 2 and 4, quartiles, top 5
features and the glyph/start/end/word group medians, for Voynich A and B, Timm in A and B page
sizes, Pliny 20-27 and the Latin Bible, both in B page sizes. The T250 model row is taken as
printed (not recomputable here).

## Question about the book
How broadly do pages differ, feature by feature, against a text whose words are shuffled over
pages.

## Favors / refutes
- Favors: every deciding value below matches under the tolerances, page counts (A 114, B 82,
  196 total, >= 30 words) and the 55-feature definition match, and the control order follows
  (Pliny < Bible < Voynich B; Timm B in the Voynich range; T250 row printed 0/0).
- Refutes: any deciding value fails by the tolerance with a concrete case (feature, text,
  value pair), or the page counts or feature count differ under every convention the reviewed
  code could use.
- Undecided: a check cannot run (e.g. feature set cannot be fixed).

## Method (own code, standard library, no import of t279/t253 scripts before counts)
1. Parse ZL3b-n.txt: page = folio id, language from `$L`, words from text lines. Pages with
   >= 30 words. Page counts must be A 114, B 82.
2. Features per text: length of one + common glyph shares + word-start + word-end + whole-word
   features, 55 in total (first pass guess; per-text "common" lists). Exact split of 55 is
   unstated: first pass blind, then the reviewed code's convention is read and the recount
   rerun under it. Both passes are kept.
3. Overdispersion = weighted between-page variance of the page share / mean over 20
   permutations (words shuffled across pages of the same text, page sizes kept) of the same.
4. Shares > 2 and > 4 of the 55; quartiles; top 5; group medians (glyph / start / end / word).
5. Draw noise: the 20-permutation estimate is repeated over seeds 0-4; SE_own = SD across seeds
   of each statistic (draws 20 = target draws, to be confirmed in the code). SE_target = SE_own
   times sqrt(20/20). A 200-permutation run is kept as a low-noise reference.
6. Hash seeds 0-4: sorted containers only; the full run is repeated at PYTHONHASHSEED 0-4.
   Two runs byte-identical.

## Tolerances (set before any count)
| Value | Tolerance |
|---|---|
| Page counts, feature count, feature definitions | exact |
| Share > 2, > 4 (percent of 55) | within 4*sqrt(SE_t^2+SE_o^2) + 0.5 point (half of last digit); SE from seed spread |
| Share at 0 or 100 (or SD 0) | pooled: pbar=(h_t+h_o+1)/(55+55+2), SE=sqrt(pbar(1-pbar)/55) per side, converted to points |
| Median, Q1, Q3, group medians (2 decimals in table; 1 decimal in group cells) | within 4*sqrt(SE_t^2+SE_o^2) + half last digit (0.005 and 0.05) |
| Top-5 feature names | exploratory; reported as overlap with printed list |

If a seed SD is under 0.2 point of a share I still use the pooled rule floor so a lucky quiet
seed set cannot make a pass impossible by tolerance of ~0.

## Deciding rows
Page counts; feature count 55; share > 2 and > 4 for the six recomputable texts; overall median
for the six texts; group medians quoted in F281 (B, Timm B, Bible, glyph/start/end/word).
Control/call: Pliny and Bible below Voynich B on share > 2; Timm B within the Voynich range
(shares and group-median shape glyph>start~end>word); the T250 row as printed.

## Exploratory rows (checked, do not decide)
Quartiles, top-5 lists, Voynich A / Timm A group medians, the committed-loader values.

## Loader
Unstated steps are listed in README.md. If the logged values reproduce only with letters in
{...} deleted (before T796), judge under that and report the committed (kept) loader beside it.
Solver unused: no `git log -1 -- solver` needed.
