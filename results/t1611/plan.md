# T1611 plan: does a scribe saving room pick the shorter spelling as the line fills?

Written before any twin list, rightwardness or null value was computed. Measure only; no decoding.

## Question and alternatives

Mechanism under test: a 15th-century scribe who sees the right margin coming writes the shorter of two
spellings of a word. If so, of two twin words differing by one inserted glyph unit, the longer sits
further left in the line (mean rightwardness r(w) > r(w+)).

Alternative: the ch/sh, o/qo and t/k drift (Feaster, ICVM 2022; T1600, T1607) belongs to particular
glyphs, which differ in shape, not length. Then longer twins show no general leftward shift.

The data can deliver both outcomes: a shuffle null sits at d = 0 and a planted shift is detectable
(checked by the positive control below). If the control cannot detect the planted size, the result is
control-failed and the manuscript is not scored.

## Data and loader

IT2a-n.txt is deciding. ZL3b-n.txt is exploratory and never changes the verdict. Data folder DL is a
command-line argument. Paths below are relative to the worktree root.

- Lines: loci whose type starts with P and whose marker is @ or + (paragraph lines, as T1600 states).
  Markers * and = (first lines of later paragraphs, short tail lines) are excluded. Chosen by this plan.
- Text cleanup, in this order:
  1. `<->` and `<~>` (drawing gaps) become a word break. Chosen by this plan.
  2. Every other `<...>` tag is removed (`<%>`, `<$>`, `<@H=2>`, ZL comments `<!...>`).
  3. ZL `[a:b]` reads as `a`, the first reading. IT2a has none.
  4. ZL `{...}` keeps its contents. IT2a has none.
  5. Commas (uncertain spaces) become word breaks, as the rule's task notes say.
  6. Split on `.`. A word with any character outside a-z (`?`, `!`, `@NNN;`, `'`, digits) is dropped
     before positions are counted. Empty strings are dropped.
- A line is kept if at least 4 words remain after dropping. Word index j runs 0..n-1.
  Mid-line words are j = 1..n-2. Rightwardness r = j / (n - 1).
- Page language (Currier A or B) comes from `$L=` of the page header. Pages without it count in the
  totals only.

## Units, types and twins

- Units: left to right, longest match first: `cth ckh cph cfh`, then `ch sh`, else one character.
- Type counts: mid-line tokens per word type, over kept lines. These counts alone choose twins.
- Candidate types: at least 30 mid-line tokens.
- Twin pair (w, w+): the unit list of w+ with one unit deleted equals the unit list of w, where the
  deleted string is re-read by the unit rule and must give the same list. Inserted unit and index are
  recorded. If several deletions work, the first (lowest index) names the unit.
- Dropped: pairs whose every explanation is a q at index 0 of w+ (word-initial q). Listed separately.
- A type may sit in several pairs (as long twin in one, short twin in another). Pairs are not
  independent. The shuffle null already contains that dependence.
- The list is written to `results/t1611/twins.csv` (IT2a) and `twins_zl3b.csv` (ZL3b) by stage `twins`
  before stage `null` exists as an output. No position is read in that stage.

## Statistics

Per pair: d = mean r(w) - mean r(w+) over mid-line tokens. Weight of a pair: n(w) + n(w+) mid-line tokens.
- Statistic C: number of pairs with d > 0 (ties count as not positive).
- Statistic D: token-weighted mean d.

## Null

1,000 within-line shuffles of the mid-line words, first and last word fixed, `random.Random(1611)`,
lines in file order. The same shuffles give null values of C and D for all pairs, for A, B (pairs with
tokens of both twins in that language), and per inserted unit.
- q99 = 990th smallest of the 1,000 values (sorted index 989). "Exceeds" means strictly greater.
- Median = mean of sorted indexes 499 and 500.

## Positive control (scored first, IT2a, then ZL3b for information)

Copy: a within-line shuffle of the mid-line words (seed 1611000 + i, i = 0..19 planted; 1611100 + i,
i = 0..19 unplanted).

Plant, a choice of this plan because the rule leaves it open. A type that is long in one pair can be
short in another, so moving only the long twins would cancel in chains. Each type gets a level: its
unit length minus the shortest unit length in its connected group of pairs. Level 0 types never move.
A type of level h makes h passes. In each pass, scanning the mid-line slots left to right, each token
of the type swaps with the mid-line word on its left with probability p (the first mid slot cannot
move). Then every pair has planted d = level(w) - level(w+) steps of .03, that is +.03 for every pair.

The probability, computed from line composition alone (no order):

    p(type) = min(1, .03 / E[s]),   E[s] = mean over the type's tokens of  ((m - 1) / m) * (1 / (n - 1))

with n words and m = n - 2 mid-line slots in the token's line. (m-1)/m is the chance a shuffled token
is not in the first mid slot, and 1/(n-1) is the rightwardness lost per slot. The swap also moves the
neighbor one slot right. This is not corrected for; the realized mean d over the 20 copies is reported.

Test on a copy: supported-rule test, that is C and D both exceed the null q99 of IT2a (or ZL3b).
Bar: planted copies passing at least 18 of 20, unplanted copies passing at most 1 of 20. Otherwise the
verdict is control-failed and the manuscript is not scored.

Expected margin over the null q99, stated before the control runs: the nominal planted D is +.03, so the
margin is .03 - q99(D). Expected planted C = sum over pairs of Phi(.03 / sigma_k), sigma_k being the
null sd of d_k. Both are computed from the null alone by stage `null` and appended to this file in
"Pre-control numbers" before stage `control` is run. If expected planted D is below 1.5 times q99(D)
or the expected pass chance is below 18/20, that is stated there; the control still runs, and its
outcome decides.

## Decision rule (IT2a, fixed)

- Fewer than 15 twin pairs: undecided; nothing is scored.
- Control missed: control-failed; nothing is scored.
- Supported (a general room-saving habit): C and D both exceed the null q99.
- Refuted: C at or below the null median.
- Mixed: otherwise.
Order of checks: pair count, control, supported, refuted, mixed.

Not deciding: ZL3b (exploratory); Currier A and B; each inserted unit; hands.

## Abstain and caveats

- Abstain (undecided) for fewer than 15 pairs. Abstain per subgroup is not applied; subgroup tables carry
  their pair counts and are descriptive.
- The null keeps every line's composition, so line-length and line-position effects on word choice are
  not tested; only order inside a line is.
- A short inserted unit (a vowel or y) can also be a different spelling of the same sound; a positive
  result would not separate a scribe's room-saving from a spelling habit tied to the line.
- Any step added after seeing values is labeled exploratory in README.md.

## Commands (from the worktree root)

    nice -n 10 python3 -I -B scripts/t1611_run.py twins   dl results/t1611
    nice -n 10 python3 -I -B scripts/t1611_run.py null    dl results/t1611
    nice -n 10 python3 -I -B scripts/t1611_run.py control dl results/t1611
    nice -n 10 python3 -I -B scripts/t1611_run.py score   dl results/t1611

## Pre-control numbers (null only; no manuscript order read)

Twin list: IT2a 150 pairs (23 dropped as word-initial q), ZL3b 155 pairs (24 dropped). Twin list sha256
(`twins.csv`) edcf756c...5103637. Levels reach 4. Plant probabilities per pass range .224 to .349
(IT2a).

| Corpus | q99 D | Planted D | Margin D | Ratio | q99 C | Expected planted C | Margin C |
|---|---:|---:|---:|---:|---:|---:|---:|
| IT2a | +.00887 | +.03 | +.0211 | 3.38 | 91 | 116.5 | +25.5 |
| ZL3b | +.00666 | +.03 | +.0233 | 4.50 | 91 | 121.3 | +30.3 |

Null medians: IT2a C 75, D +.0001; ZL3b C 77, D -.0001. The plant sits well above 1.5 times q99(D), and the
expected planted C clears q99(C) by more than 25 pairs, so the control is expected to pass.
Output of stage `null`: `null_it2a.json`, `null_zl3b.json`.
