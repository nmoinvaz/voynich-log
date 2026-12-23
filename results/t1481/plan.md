# T1481 plan: recount of T305

## Disclosure before any count

The rule allows reading only the docstring of scripts/t305_seriate.py before the blind pass.
A faulty text filter printed about its first 60 lines. Seen: the docstring, the import lines,
the constants (seeds 21-25, 20 negative runs, 30 commonest words, 50 starts, 10000 permutations,
the four pairs), line_lengths, d2_matrix, cos_matrix, plen and the first six lines of improve.
The first pass is therefore not blind for those parts. Not seen: the rest of the path search,
the spectral order, the loader, the sheet builder, the odd/even split, both simulators and main.
No other script or output of the reviewed task was opened.

## What is counted

Sheet count, chance |rho|, the controls table (four pairs), the method pick, the control gate,
the Voynich split-half R table, the share of negative runs at or above, p, the call, the full-text
order, its binding correlation and permutation p, same-quire neighbors, and the quire M and T
path ranks.

## First pass (natural reading)

1. ZL3b from the data folder. Page variables from the page header. Keep loci of type P.
2. Drop <...> comments; <-> and <~> split words; [a:b] takes a; @nnn; codes and braces are dropped,
   letters inside braces kept. Split on . and , and keep words made of a-z only.
3. Sheet = (quire $Q, bifolio $B). Set: sheets whose text pages all have $I=H, $L=A, $H=1.
   A sheet's text is its pages in folio order.
4. Odd and even lines: the 1st, 3rd, ... and 2nd, 4th, ... paragraph lines of each page.
5. cos distance as stated, the 30 commonest words taken from the texts being compared.
6. Path: 50 random starts, 2-opt (segment reversal) and or-opt (segments of 1-3) to a local optimum,
   seed 1. Spectral: similarity max(d) - d, unnormalized Laplacian, sheets sorted by the Fiedler vector.
7. Recovery and R are |Spearman| between positions. Binding order = sheets by first folio.
   Chance and permutation p use 10000 shuffles.
8. d2 (the 55 features are not stated) and both simulators (not stated) are not attempted in this pass.

## Second pass (reviewed conventions)

After the first pass is pushed, the reviewed code and what it imports are read, not imported or run.
Each convention is reimplemented in scripts/t1481_*. Loader: as it ran when T305 was logged, with the
committed loader's values beside it if they differ. Judgment is on this pass.

## Tolerances

SE_own and SE_target are standard errors; h is half the last printed digit.

| Value | Tolerance |
|---|---|
| sheet counts, distances, orders without draws (spectral on real text, quire path ranks) | exact to the last printed digit |
| mean over n simulated runs (recovery, neighbors, R, negative mean) | 4 sqrt(SE_t^2 + SE_o^2) + h; SE_o = sd / sqrt(n_o), SE_t = SE_o sqrt(n_o / n_t) |
| negative max | same form; SE_o = bootstrap sd of the max over own runs (2000 resamples) |
| share or p (hits out of draws) | same form with binomial SE; if either share is 0, 1 or at 1/(draws+1), both SE use pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2) |
| one value that depends on random restarts (path R, path order vs binding) | 4 sqrt(2) sd + h; sd over 20 restart seeds; if sd = 0, h |
| chance rho (mean over shuffles) | 4 sqrt(SE_t^2 + SE_o^2) + h; SE_o = sd / sqrt(n_o) |

n_t is the draw count the reviewed code ran. A value that depends on set or dict order is run under
hash seeds 0 to 4 and judged by the spread. A control gate decided by one draw is judged by the same
tolerance, not as exact.

## Deciding rows

Sheet count; chance; every cell of the controls table; the pick; the control gate (PASS); Voynich
cos + path split-half R, the share of negative runs at or above it, p, and the call.
Checked but not deciding: the other three Voynich R rows, the full-text order, binding, same-quire
neighbors, quire M and T.

## Decision

supported if every deciding value matches and the control outcomes and call follow; refuted if one
fails, with a concrete case; undecided if a check cannot run.
