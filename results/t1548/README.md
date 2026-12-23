# T1548: recount of T058's edge coupling across verse ends

**Verdict: supported, with two limits.** Every deciding value matches under the tolerances written in `plan.md`, and the controls pass. The call follows: only Vietnamese falls below 30%, and the Voynich line break (about -6% to 8%) is below every verse boundary (20% to 90%). Limit 1: this is not a blind recount, because two forbidden sources were printed in full by mistake (below). Limit 2: the shares are noisy single draws, and the tolerance rule is wide for them.

## Independence lapse
The docstring command (`awk 'NR==1||!/"""/{print} /"""/&&NR>1{exit}'`) does not stop at a docstring that opens and closes on line 1. It printed all of `t058_edge_verses.py` and `t056_edge_lines.py` (loader, `excess`, 5-seed baseline, subsample call). Nothing was run or imported. `t045_separators.py` printed only its docstring head. I also read `results/t796/README.md`, which gives F050's current-loader shares (A -6%, B 7%). So the Bible and Voynich conventions below were known when I wrote my code. `vx.py` and `t045`'s `mi` were read only after `grid.md`'s pre-reading counts were saved.

## Results (R = 300 replicates, own subsample and shuffle seeds)

| Text | Verse ends | Within excess: target / own (SD) | Across excess: target / own (SD) | Share: target / own (SD) | Match |
|---|---:|---|---|---|---|
| Latin | 5,999 / 5,999 | +0.020 / +0.0302 (0.0047) | +0.013 / +0.0125 (0.0013) | 64% / 42.6% (8.4) | yes |
| Italian | same | +0.099 / +0.0908 (0.0076) | +0.034 / +0.0337 (0.0014) | 34% / 37.4% (3.6) | yes |
| Vietnamese | same | +0.203 / +0.2061 (0.0126) | +0.040 / +0.0407 (0.0020) | 20% / 19.8% (1.6) | yes |
| German | same | +0.086 / +0.0740 (0.0070) | +0.040 / +0.0396 (0.0013) | 47% / 54.0% (5.6) | yes |
| Finnish | same | +0.017 / +0.0179 (0.0043) | +0.013 / +0.0151 (0.0011) | 79% / 90.0% (26.3) | yes |
| Voynich A (logged-era loader) | 9,675 / 1,443 pairs, exact | +0.119 / +0.1303 (0.0187) | -0.010 / -0.0082 (0.0032) | -9% / -6.4% (2.7) | yes |
| Voynich B (logged-era loader) | 20,572 / 2,385 pairs, exact | +0.250 / +0.2480 (0.0161) | +0.016 / +0.0199 (0.0021) | 6% / 8.1% (1.0) | yes |

- Verse-end counts and Voynich pair counts are exact.
- Tolerance per value: 4*sqrt(SD^2 + SD^2/R) + half the last printed digit (`checks.csv` column `tolerance`).
- The target ran one subsample (seed 1) and five shuffles, so its single-run SD stands for its SE.
- Under the target's own seeds (subsample `Random(1)`, shuffles 0 to 4) my code returns the logged values to the printed digit for all five languages and both Voynich texts (`values.md`, `grid.md`, last column). This shows the same code path, not independence.
- Calls: share of replicates under 30%: Latin 3%, Italian 0%, Vietnamese 100%, German 0%, Finnish 0%. T058's own rule (entries explain the Voynich if languages fall below 30%) is not met, so refuted as logged.
- Controls (`controls.md`): with verse order shuffled, the across excess is within 0.0014 of 0 in all five languages (pass). Vietnamese-tok.xml gives the same verse count; the reviewed code reads `Vietnamese.xml`.

## What the numbers say beyond the match
- The logged shares are one draw each. The replicate means differ from them by up to 21 points (Latin 64% vs 42.6%, Finnish 79% vs 90%, SD 26). The tolerance rule passes them, but the table's two-digit precision overstates what one subsample shows.
- The logged Latin within excess (+0.020) sits 2.2 SD under the replicate mean (+0.030). That makes Latin's share look higher than it is on average.
- Finnish and Latin within excess are near 0.02, so their shares are ratios of small numbers.
- The call holds anyway: Vietnamese is under 30% in all 300 replicates and the other four are under 30% in 0 to 3%.
- The Voynich shares (-6.4% A, 8.1% B) stay well under Vietnamese (19.8%).
- Verses are the first 6,000 segments only (Genesis into Exodus), and not every verse end is a sentence end (F051's own caveat).

## Voynich loader
Loader choice decides the Voynich counts:

| Loader | A within / across | B within / across | Reproduces T056 counts |
|---|---|---|---|
| logged-era (letters inside `{...}` deleted) | 9,675 / 1,443 | 20,572 / 2,385 | yes |
| committed (letters kept) | 9,637 / 1,443 | 20,530 / 2,384 | no |

The Voynich values above are judged under the logged-era loader. Under the committed loader the shares are A -5.3% (SD 2.6) and B 7.8% (SD 1.0), also inside tolerance (`checks.csv` rows with `rev,keep` are marked `info`, since the counts differ by design). They are -5%/8% against logged -9%/6% and T796's -6%/7%.

My first grid (loci P-only or all, comma, braces, `?`) matched none of the four counts (best: A across 1,443 exact, B across 2,395 vs 2,385). It is saved in `grid.md` and `explore.txt` as exploratory work. The missing step was dropping any word that is not all `[a-z]`.

## Unstated steps (plan defects, not failing checks)

| Step | Reviewed code's convention | Where stated |
|---|---|---|
| Verse cap | first 6,000 `<seg>` elements (5,999 ends) | not in report or task row; inferred from 5,999 |
| Verse parse | `<seg ...>` text, html-unescape, NFC, lowercase; words are runs of letters and marks | not stated |
| Edge unit (Bible) | single character: last of word a, first of word b | not stated |
| Empty verses | dropped; ends pair surviving neighbors | not stated |
| Vietnamese file | `Vietnamese.xml` (not `-tok`) | not stated |
| Edge MI | plug-in MI in bits, no bias correction | not stated |
| Baseline | start glyphs shuffled among the same pairs, mean of 5 shuffles (seeds 0 to 4) | "own-start shuffle" only |
| Subsample | `Random(1).sample` of within pairs, size = across pairs, within pairs of one verse | "equal-size" only |
| Languages | German and Finnish are run, although the task row names only Latin, Italian and Vietnamese | row vs report |
| Voynich file and language | `ZL3b-n.txt`, `$L=A|B` page header | not stated in T056's report |
| Voynich loci | `[@+*=~&]?P\w?` lines only; paragraph = one page | row says "same paragraph" |
| Voynich words | `[a:b]` takes `a`; `<->` and `,` split words; `<...>` removed; words kept only if all `[a-z]` (drops `?`, `'`, `@NNN;`) | not stated |
| Glyph units | cth ckh cph cfh ch sh as units | not stated in T056 |
| Braces | logged-era deletes letters inside `{...}`; committed keeps them | task note; counts decide |
| Unused argument | `excess(pairs, seed_pool)` ignores the pool | code only |

## Files
- `plan.md`, `plan.sha256`: written before any count (hash and time of writing)
- `checks.csv`: 47 checks, 0 failing, 3 info rows (committed loader)
- `controls.md`, `values.md`, `grid.md`, `explore.txt`, `run.log`
- `scripts/t1548_recount.py` (run `python3 -I -B scripts/t1548_recount.py dl results/t1548`), `scripts/t1548_explore.py`

Two runs gave byte-identical output. Hash seeds 0 to 4 gave identical output on the earlier script version (the only later change is the `info` label); no set or dict order enters the numbers. Run time about 8 min per run.

## Open leads
- Report shares with replicate SDs; one-seed shares are not stable to 20 points for Latin and Finnish.
- Not tested: whether verse ends that are also sentence ends keep less coupling than the rest.
