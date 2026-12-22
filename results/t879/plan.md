# T879 plan (frozen before any gate, control or arm statistic)

Issue #482, script `scripts/t879_decomp.py`, seed `Random(f"879:{label}")`. The issue's rule is the rule; this file fills in what it leaves open.

## Reading and base

As T865: P-lines of ZL3b-n and IT2a-n by page language A or B, gap marks `<->` and `<~>` read as spaces, tokens `[a-z]+` only. Cells ZL3b-A, ZL3b-B, IT2a-A, IT2a-B. z is the centered mid-rank of the token's type count over the cell. s2 is the variance of z. `full` is the cell's filed T865 delta (`results/t865/scores.csv`): IT2a-A .0365, IT2a-B .0590, ZL3b-A .0432, ZL3b-B .0506. h = full / 2. The null is T865's: words move among the slots of their page, line breaks kept as slots, 10,000 draws.

## Arms

- **N (V1).** Near = identical type or glyph edit distance 1 (one substitution, insertion or deletion over the glyph tokens `ch|sh|[a-z]`). Near pairs are dropped from the observed order and, after each shuffle, from every shuffled order. dN = (kept-pair sum of z_i z_j minus its mean over the shuffles) / (mean kept pairs x s2). p_pos and p_neg are empirical from the same 10,000 draws.
- **J (V2).** The null exchanges words only among tokens with the same page, first glyph and last glyph. The expectation is exact: class mean times class mean across two classes, (S^2 - Q) / (n (n - 1)) inside one class. dJ = (sum of z_i z_j over all in-line adjacent pairs minus that expectation) / (pairs x s2). p from 10,000 class-exchange draws centered on the analytic expectation. Paragraph-first status is not held (deviation from T829).
- **L (V3).** Pooled in-line pairs at lags 2, 3, 4, 5. d25 = (sum of z_i z_(i+lag) minus the exact within-page expectation) / (pairs x s2). p from 10,000 within-page shuffles. Upper bound: page bootstrap, 10,000 draws, 97.5% quantile.
- Cell calls. N and J: accounts if d <= h and p_pos > .0025; remains if d > h and p_pos <= .0025; otherwise undecided. L: reaches if d25 >= +.02 and p_pos <= .0025; confined if the upper bound is under +.02; otherwise undecided.
- Verdicts. V1 from arm N, V2 from arm J: supported if all four cells account, refuted if all four remain, otherwise undecided. V3 from arm L: supported if all four reach, refuted if all four are confined, otherwise undecided. A failed arm is control-failed on its own and the others proceed.
- Natural side for N and J: delta < 0 with p_neg <= .0025 (not the -.05 bar).

## Plants (gates only, all on the cell's own words, only the order inside each page redrawn)

Each plant is a permutation inside each page. Parameters are bisected on the mean of 8 copies with common random numbers; the direction of each bisection is stated in code, never taken from the target.

| plant | construction | calibrated to |
|---|---|---|
| near (source for N) | scramble, then slot j+1 swapped for a same-page identical or near token with probability q | full = T865 target (bar + 2 sd: .0696, .0635, .0699, .0635) |
| junction (source for J) | tokens ranked by their (first glyph, last glyph) class mean of z, matched to slots keyed by a random sign per line, mix m | full = T865 target |
| generic | T865's plant-same (random sign per line, rank match on z) | full = T865 target |
| natural-side N | T865 alternation plant at full -.15, then near swaps with probability q | full = filed delta |
| natural-side J | junction plant at m1 = .4, then tokens re-dealt inside each (page, first, last) class by alternation at strength m | full = filed delta |
| window 6 (L) | key = sqrt(1-m) g + sqrt(m) w, w a moving sum of 6 normals, so the link decays over lags 1 to 5 | pooled d25 = .02 + 2 sd of the d25 null |
| window 2 (L) | same with a window of 2, so the link sits at lag 1 | full = filed delta |

Plants were chosen on plants and Bible controls only. Rejected before the gates, on plants only: a swap-based junction plant (its link sat mostly in near pairs, so arm N removed it, and it could not reach the target in the B cells); a greedy sequential junction plus alternation plant (arm J reached p_neg <= .0025 in only 55 to 72% of copies in the B cells at the filed delta).

## Gates (per cell and arm, run before any arm statistic on a manuscript order)

Counts are of copies; the J arm uses 500 copies and a 200-draw normal-approximation null per copy (sd from 200 class-exchange draws, mean from the analytic expectation).

| arm | gate | bar |
|---|---|---|
| N (1,000 copies) | near plant called accounts | >= 900 |
| N | natural-side N plant negative at p_neg <= .0025 | >= 900 |
| N | generic plant called remains | >= 900 |
| N | near plant leaves arm J remains | >= 800 |
| N | scramble false remains | <= 30 |
| N | each plant keeps every page's multiset (10 copies each) | exact |
| J (500 copies) | junction plant accounts | >= 450 |
| J | natural-side J plant negative at p_neg <= .0025 | >= 450 |
| J | generic plant remains | >= 450 |
| J | junction plant leaves arm N remains | >= 400 |
| J | scramble false remains | <= 15 |
| J | analytic expectation against a 200-draw mean, max |z| over 3 scrambles | <= 3.5 |
| J | multiset kept | exact |
| L (1,000 copies) | window-6 plant at pooled bar + 2 sd reaches | >= 900 |
| L | window-2 plant at the lag-1 filed delta confined (bootstrap of 1,000 draws) | >= 800 |
| L | scramble false reaches | <= 30 |
| L | confined reachable: 200 scrambles, 1,000-draw bootstrap | >= 160 |
| L | multiset kept | exact |

Amendment to the issue's bars, made before any gate file was written or arm statistic computed: the window-2 gate bar is 800, not 900. A plants-only trial (1,000 copies, A cells) gave 871 and 881 confined, while 177 and 183 of 200 scrambles are confined: at A-cell size the test cannot call confined more often than about 88% even on a null, so a 900 bar contradicts the 160 of 200 reachability bar. 800 is the same 80% as that bar. The B cells reached 60 of 60 in a 60-copy smoke run.

## Controls (190 Bible stretches, T848's set; verses are lines; 400-word pseudo-pages; 2,000 draws; glyphs are single characters)

- Arm N natural negative >= 152 of 190. Arm J natural negative >= 133 of 190.
- 10 scrambles per stretch (1,900): false remains at most 57 for arm N, at most 57 for arm J (200-draw null per scramble), false reaches at most 57 for arm L. h for the controls is the mean of the four cell h values.
- `python -I` with a random hash seed reproduces one gate file and one controls part byte for byte.
- The Bible median of dN, dJ and d25 are printed beside (info rows; natural lags 2 to 5 have no gate).

## Beside (no verdict)

Lags 2, 3, 4, 5 one at a time; arms N and J together (class exchange with near pairs dropped after each draw); Timm's 20 texts and the Naibbe ciphertext under each arm (400-word pseudo-pages, 2,000 draws); the Bible natural lags 2 to 5.

## Files

`reader.csv`, `nullsd.csv`, `gates_*.csv`, `gates.csv`, `controls_part*.csv`, `controls_stretches.csv`, `controls.csv`, `determinism.csv`, `scores.csv`, `beside.csv`, `README.md`, `decomposition.svg`.
