# T1548 plan: recount of T058 (edge coupling across verse ends)

Written before any count. Python standard library only. Script: `scripts/t1548_recount.py`.

## Independence note (read first)
The instruction was to print only the docstring of each forbidden script. My awk command did not stop
at a one-line docstring and printed the whole source of `t058_edge_verses.py` and `t056_edge_lines.py`
(loader, `excess`, the 5-seed baseline, the subsample call). Nothing was run or imported. `t045_separators.py`
(`mi`), `vx.py` and `repeat_screen.py` were not read. Reading `results/t796/README.md` also showed the F050
current-loader values (A -6%, B 7%). So this recount is NOT blind to T058's and T056's conventions. It is
an independent reimplementation of code whose conventions I had seen. The README repeats this and the
verdict is worded accordingly.

## Question
Does T058's table (F051) follow from its stated rule when recounted by a second implementation?

Target values (results/t058.md; Voynich from results/t056.md):

| Text | Within | Across | Share |
|---|---:|---:|---:|
| Latin (5,999 verse ends) | +0.020 | +0.013 | 64% |
| Italian | +0.099 | +0.034 | 34% |
| Vietnamese | +0.203 | +0.040 | 20% |
| German | +0.086 | +0.040 | 47% |
| Finnish | +0.017 | +0.013 | 79% |
| Voynich A (1,443 across) | +0.119 | -0.010 | -9% |
| Voynich B (2,385 across) | +0.250 | +0.016 | 6% |

Voynich counts from T056: A 9,675 within / 1,443 across, B 20,572 / 2,385.

## Rule rebuilt
- Verse text: each `<seg ...>..</seg>` of `dl/bible/<Lang>.xml` in file order; html-unescape, NFC, lowercase;
  words are runs of Unicode letters and marks (categories L*, M*). Verses with no words are dropped.
- Cap: the first 6,000 `<seg>` elements. Not stated in the report; inferred because 5,999 ends = 6,000 - 1.
- Edge pair: (last character of word a, first character of word b).
- Within pairs: adjacent words inside one verse. Across pairs: last word of verse i with first word of verse i+1.
- Equal size: within pairs are subsampled to the number of across pairs (without replacement).
- Edge MI: plug-in mutual information in bits between end character and start character of the pairs.
- Own-start shuffle baseline: for the same pairs, shuffle the start characters among themselves, MI of the
  shuffled pairs; mean over 5 shuffles. Excess = MI - baseline mean. Share = across excess / within excess
  (within excess computed on the equal-size subsample).
- Voynich: ZL3b-n.txt, page language from `$L=A|B`, lines of one page = one paragraph, words split at `.`,
  glyph units cth ckh cph cfh ch sh as single units, edge = last unit / first unit. Across pairs = last word of
  a line with the first word of the next line on the same page. Same equal-size subsample and baseline.
- Voynich loader grid (pick the cell that reproduces all four T056 counts exactly; if several, say so):
  loci {all, P only} x comma {word break, deleted} x braces {letters deleted (logged-era), letters kept
  (committed)} x `?` {deleted, word dropped}. `[a:b]` takes `a`; `<...>` and `@NNN;` removed; apostrophes removed;
  `<->` is a word break. Counts must match to the digit. If the logged counts reproduce only under the
  letters-deleted braces, that is the logged loader; both are reported.

## Tolerances (fixed now)
- Counts (verse ends, Voynich pairs): exact.
- Excess and share values depend on draws (one subsample with seed 1, five shuffles with seeds 0..4 in the
  target). I run R = 300 replicates (own subsample seed, own five shuffles) for each text. For each value:
  SD1 = SD over replicates (stands for SE_target: the target is one single run), SE_own = SD1 / sqrt(R).
  Tolerance = 4 * sqrt(SD1^2 + SE_own^2) + half the last printed digit (0.0005 for excess, 0.5 point for share).
  Match if |mean over replicates - target| <= tolerance. The `across` excess has only shuffle variance
  (all across pairs used); the `within` excess has subsample and shuffle variance.
- Also reported (not used to decide): the value under the convention seeds (subsample Random(1), shuffles
  0..4). Matching it exactly shows the same code path, not independence.
- Hash seeds 0..4: no set or dict order enters the numbers (dicts are insertion-ordered); I run all five
  seeds and require byte-identical output.
- Two runs of the final script must be byte-identical.

## Deciding rows
1. Verse-end counts, five languages (exact 5,999).
2. Within excess, across excess and share, five languages.
3. Voynich A and B across/within shares and the four line-pair counts, under the loader that reproduces them.
4. F051 call: every verse share >= 20%, only Vietnamese < 30%, and the Voynich shares (max 6%) below every
   language share. T058's own rule (entries explain the Voynich if languages fall below 30%) is judged refuted
   when not all of the languages listed are below 30%.

## Verdict
- supported: every deciding value matches and the call follows.
- refuted: one deciding value fails (the case is named as file:line in checks.csv).
- undecided: a check cannot run.
Unstated steps are listed as plan defects, not failing checks. Control: the equal-size shuffle baseline on
shuffled-verse pairs should give excess near 0; run first and kept.

## Controls (run first)
- C1: across pairs formed from random word pairs (verses shuffled order for the "across" side makes the pairing
  random): across excess should be ~0 for every language.
- C2: Vietnamese.xml vs Vietnamese-tok.xml verse counts, reported only.
