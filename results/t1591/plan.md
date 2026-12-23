## T1591: independent recount of T614 (plan, fixed before any count)

Issue #1194. Measure only, no decoding.

### Sources read before the counts

`results/t614/controls.md`, `results/t600/controls.md`, `results/t600/plan.md`, the T595, T600 and T614 rows,
F712, the issue, and the module docstring of `scripts/gates.py` (printed with the header-only command; it names
edge MI in bits and says a text is a list of lines of words of symbols). Not opened: `results/t614/plan.md`, the
T614 JSON and log files, and any T614 or T600 script or import.

Held from earlier tasks, and stated here: a memory note says an inherited line loader drops fRos and joins words
across `<~>`, and notes mention a logged-era brace reader and a cleaner that keeps `?` words. The plan below does
not use them; they are checked after the counts are committed. `t130_133`, which T600's plan names as its loader,
is on the list of code read in earlier tasks. Its text is not recalled.

Runner: the issue names surface-laptop-4; the coordinator assigned this Mac. Python 3.14 standard library.

### What is counted

1. Hand 1, 500-word blocks in binding order: word count, block count, edge excess per block, Spearman rho.
2. Control 1: 200 page shuffles of hand 1. Share with p < .05, SD and 95th percentile of the permuted rho.
3. Control 2: 200 planted trends. Share with p < .05, median, 5th and 95th percentile of rho.
4. T600's planted trend with 1,000-word blocks, 200 draws: median rho (F712 quotes +.62).
5. Hand 1's rho at 500 words (F712 quotes -.14). Computed to check the caveat only. No hand is scored.

### Parse steps

- File `dl/ivtff/ZL3b-n.txt`. Page variables `$Q` and `$H` come from the page header line. Hand 1 pages are
  `$H=1`, hand 2 pages `$H=2`.
- Page order: quire letter, folio number, recto before verso, subpage digit. Pages with no folio number sort by
  file position inside their quire.
- Lines: loci whose type starts with `P`. Comments `<!...>` removed. `<->` and `<~>` become a word break; other
  `<...>` marks removed. `[a:b]` takes the first reading. `{...}` keeps its letters. `@NNN;` becomes one unknown
  symbol `?`.
- Words split on `.`, `,` and spaces. Characters other than letters and `?` are removed. Empty words dropped;
  words holding `?` kept. Empty lines dropped.
- Symbols: `cth`, `ckh`, `cph`, `cfh`, `ch`, `sh` are one symbol each; every other character is one.
- Blocks: the hand's words in page order, contiguous blocks of exactly 500 words, a line cut at the block end
  and its remainder opening the next block; the tail under 500 is dropped.
- Edge excess: over adjacent word pairs inside a block line, plug-in mutual information in bits between the last
  symbol of the left word and the first symbol of the right word, minus its mean over 20 shuffles of the words
  inside each line (`random.Random(0)` afresh for each block).
- rho: Spearman of block index against edge excess, average ranks for ties.
- p: pages of the hand permuted, recut into blocks and rescored; p = (1 + #{rho_perm >= rho}) / (1 + draws).
  Real order and control 1 share one set of 2,000 page permutations (`Random(614)`), which has the same
  distribution as fresh permutations per shuffle. Permuted rho SD and 95th percentile come from that set.
- Page shuffles of control 1: one stream, `Random(6001)`.
- Plant: one stream, `Random(6000)`, over 200 draws. Hand 1 lines in binding order; a line's block is the number
  of words before it divided by 500, capped at the last full block; with probability .5 * block / (blocks - 1) it
  is replaced by a uniformly chosen hand-2 line of the same word count (kept if none exists). Lines stay on their
  pages. Each plant draws 300 page permutations from `Random(614000 + plant index)`.
- T600 plant: the same with 1,000-word blocks, no permutations.
- Percentiles: linear interpolation between order statistics.

### Gates and call

Gate 1: share of the 200 page shuffles with p < .05 in [2%, 8%]. Gate 2: share of the 200 plants with p < .05 at
least 80%. Either failing gives control-failed, hands not scored.

### Tolerances

With n the draw count (mine as above; the target's as its code ran it, read after the counts are committed).
Each draw-based value matches if |target - own| <= 4 * sqrt(SE_target^2 + SE_own^2) + half the last printed
digit.

| Value | SE | Half digit |
|---|---|---|
| share (6.0%, 49.5%) | sqrt(s(1-s)/n); at 0, 1 or the floor in either run, the pooled sqrt(pbar(1-pbar)/n), pbar = (hits_t + hits_o + 1)/(n_t + n_o + 2) | 0.05 points |
| permuted rho SD (0.23) | SD / sqrt(2(n-1)) | .005 |
| percentiles and medians (+.38, +.40, +.13, +.58, +.62) | SE_own: SD of the statistic over 2,000 bootstrap resamples of my draws (`Random(1591)`); SE_target = SE_own * sqrt(n_own / n_target) | .005 |
| hand 1 rho (-.14) | SD of rho over 100 shuffle-seed streams (seeds 0-99), same for both | .005 |

Counts (200 page shuffles, 200 plants, 300 and 2,000 permutations, bars 80% and 2-8%, block sizes) are exact.

### Deciding rows

6.0%, SD 0.23, +0.38, 49.5%, +0.40, +0.13, +0.58, +0.62, -0.14, the fixed counts, both gate outcomes and the
control-failed call. T600's other numbers are printed beside and decide nothing.

`supported` if every deciding value matches and the gates and call follow. `refuted` if one fails, with a concrete
case. `undecided` if a check cannot run. Where T614's code takes a step left open above, its convention is
adopted, listed in `unstated.csv`, and the numbers are judged under it; the tolerances do not change. If the
logged values reproduce only with the loader as it ran when T614 was logged, they are judged under that loader
and the committed loader's values are reported beside them.
