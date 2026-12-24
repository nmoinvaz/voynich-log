# T1789 plan (issue #1395): do the codebook models reproduce the merge signature?

A new test, not a recount. Measure only. No model, Timm, Naibbe, raw German or ZL3b value of this
task is computed yet. Seen before this plan: the tables of `results/t1776/explore.md` (the German
plant forecast included), `results/t1776/score.json`, T1774's and T1787's results, and the rule in
the issue.

## Inputs

- Models: the nine of `scripts/t1774_gen.py`: T213, T333, T335, T466, T467, T486, T530, T544, T546,
  at their registered settings, sections A and B. Imported, never edited. Plaintext and table files
  are the ones T1774 read (`~/Source/voynich-research`, `~/Source/voynich-log/dl`).
- Timm: `~/Source/voynich-log/dl/timm_gen/repo/executable/generate/generated_text.txt`, sha256
  1e954a17b157e83f04ea21353ba877f70084b828b812fab3944347ac2888dc11.
- Naibbe (beside only): `~/Source/voynich-research/voynich_20261028/controls/generated/naibbe_ciphertext.txt`,
  sha256 0a513353388ab77af3650c2e9906bc8d5d9563f90bee3fa34ebc7f4089891f60.
- German: `t1768_lib.sentences("German")`, `~/Source/voynich-log/dl/bible`.
- ZL3b (beside only): `t1768_lib.voynich()`, which checks the file's sha256.
- Solver: not called. Last solver commit at this checkout: `git log -1 -- solver`, written in the
  README. It is not built.

## Units, lines and tokens

- Model text: one line of the output file is one line. A word is the glyph list the model wrote.
- Timm and Naibbe: lines starting with `#` are skipped. A line splits at spaces, periods and commas.
  A word with a character outside a-z is dropped. Glyphs are `vx.glyphs`. This is T1774's reading.
- German: letters, one word stream cut into lines of 9 words.
- Tokens: the first 11,000 of each text and section in line order, by `take`.

## Statistic, frozen

`runs`, `cut`, `link` and `take` in `scripts/t1789_lib.py` are copied unchanged from
`scripts/t1776_explore.py` at 034a077a. `runs` is included because `cut(w, 9, 9)` calls it. The gate
script compares the four source texts.

- Merge: `cut(w, 9, 9)`.
- Link: mutual information between neighbors in a line, less its mean over 5 shuffles.
- G: link after the merge over link before. Undefined when the link before is at or below 0.
- Removed: 1 - types after / types before.

## Bands, fixed by the issue

| Section | G | Removed |
|---|---|---|
| A | 1.926 ± 25% (1.4445 to 2.4075) | .632 ± .10 (.532 to .732) |
| B | 1.641 ± 25% (1.23075 to 2.05125) | .600 ± .10 (.500 to .700) |

Bounds included. A text matches a band when its median G and its median removed are both inside.

## Choices the issue leaves open

1. Shuffle seed. Each `link` call gets a fresh `random.Random(1776)`, as T1776's score did for the
   IT2a values the bands come from. Before and after share the same shuffles.
2. A model's 5 values are generator seeds 1 to 5. Each section takes the median G and the median
   removed, separately.
3. An undefined G. A section with any undefined G among its 5 seeds matches no band.
4. Timm has one text with no sections. It is scored whole (it has fewer than 11,000 words) and held
   against both bands, as `scorecard.control_streams` gives the whole text to A and B. T1774 did not
   split it either. It has no generator seeds, so its 5 values are shuffle seeds 1776 to 1780 and it
   takes their median. Naibbe is handled the same way, cut at 11,000 words.
5. Generator seeds 1 to 5 go to the model functions of `t1774_gen.py`. Its `main()` is not used,
   because for T467, T486, T530, T544 and T546 it opens a saved file that exists only at the
   registered seed. No seed's lines are appended to another's. A text with fewer than 11,000 words
   makes its model section not run.
6. Set order. The score step runs twice, under `PYTHONHASHSEED` 0 and 4, and every text's sha256 and
   every value must agree. If a text differs, it is also generated at 1, 2 and 3, the spread is
   reported and `PYTHONHASHSEED` 0 decides.

## Gate, run and committed before any model, Timm or Naibbe value

| Control | Bar |
|---|---|
| Reproduction: each model section at T1774's registered seed, `PYTHONHASHSEED` 0 | the text's sha256 and T1774's check values equal `results/t1774/gen.json`, 18 of 18 |
| Positive: `python3.14 -B -s scripts/t1776_explore_plant_band.py <worktree> German` | its output equals the German table of `results/t1776/explore.md`, line for line |
| Positive: the 3-spelling rows of that output | median G and median removed inside band A |
| Negative: raw German, the same five 11,000-token runs, unplanted | median G and median removed match neither band |

Any bar missed: **control-failed**. No model, Timm or Naibbe text is scored. The reproduction step
only regenerates texts and compares hashes. It computes no G.

The positive control shows that band A can be met. No control shows that band B can be met: the
forecast's plant misses B on G (2.067 against at most 2.051).

## Decision

| Verdict | Rule |
|---|---|
| supported | at least one model matches A and B, and Timm matches neither band |
| refuted | no model matches either section |
| undecided | anything else |

Abstain, **undecided**: the two runs differ in a value; an input hash differs; or the verdict would
be refuted while a model section was not run (a script raised, or a text had under 11,000 words). A
model section not run matches nothing for supported.

## Beside, not deciding

- Every model section: G, removed, types, one-off share and link before, each a median of 5 seeds,
  and whether types (within 10%), one-off share (within .03) and link (within 25%) fall in T1787's
  bands around its IT2a values: A 3228, .6976, .0817; B 2593, .6788, .1587.
- ZL3b A and B, compared with T1776's printed values.
- Naibbe.
- The verdict at shuffle seeds 1777 to 1780.

## Runs

Python 3.14 standard library, at most 2 processes at `nice -n 10`. `scripts/t1789_gate.py`, then
`scripts/t1789_score.py` twice. Model texts are not committed; their sha256 are.
