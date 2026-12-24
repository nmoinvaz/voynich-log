# T1778 plan: do the junction models match the Voynich glyph by glyph?

Issue #1384. Written and pushed before any per-glyph model value.

## What is already seen

- explore.md: for ZL3b, IT2a and Naibbe, U_space, the count of glyphs below it
  and the median glyph U.
- T1774: each model's U_space, S, eligible count and median glyph U.
- Per-glyph U_g has not been read for any text.

## Statistic

`scripts/t1778_stat.py`. `per_glyph()` runs the loop of T1774's `measure()`
with the frozen `u()` and keeps the glyph names. It asserts that U_space,
eligible count and count below equal `measure()`'s on the same text and seed.

- Seeds 1774 to 1778, as in T1774. A deciding U_g or U_space is the median of
  the five. Each seed's verdict is reported too.
- Shared glyphs: eligible (at least 1,500 triples) in both texts compared.
- rho: Spearman over the shared glyphs, ties given average ranks.
- J: Jaccard overlap, over the shared glyphs, of the sets with U_g below that
  text's own U_space. 0 when exactly one set is empty.
- Match: at least 5 shared glyphs, rho and J at or above their bars.

Chosen here, where the rule is silent:

- J's sets are cut to the shared glyphs. The other reading, each text's own
  eligible glyphs, is reported as `J_own_sets`.
- J is 1 when both sets are empty.

## Texts

- ZL3b and IT2a: `t1768_lib.voynich()`, Currier A and B.
- Naibbe: `voynich_20261028/controls/generated/naibbe_ciphertext.txt` in the
  archive checkout, read as `eva_text()` of the explore script, SHA-256 in
  gate.json. The one text is compared with ZL3b A and with ZL3b B.
- Models: the texts T1774 scored, checked against the SHA-256 in
  results/t1774/gen.json. Nothing is regenerated. T213, T333 and T486 decide.
  T335 is reported only.

## Gate (before any per-glyph model value)

Judged on the medians. Any failure is control-failed, and no model is scored.

1. Positive: IT2a against ZL3b has rho >= .8 and J >= .7, in A and in B.
2. Negative: Naibbe against ZL3b does not reach rho >= .6 and J >= .5 with 5
   shared glyphs, in A or in B.

Both can be foreseen, so passing shows little. IT2a transcribes the same pages,
and explore.md's counts for it are near ZL3b's. Naibbe has no glyph below its
space and ZL3b has some, so J is 0 unless those glyphs are not shared. The
positive control does not show that an independent sample of the same process
would reach rho .6.

Not deciding, reported with the gate: ZL3b A against ZL3b B, the manuscript's
own two sections under the models' bars.

## Decision rule

A model matches a section at rho >= .6, J >= .5 and at least 5 shared glyphs.

- **supported**: T213 or T333 matches both A and B.
- **refuted**: none of T213, T333 and T486 matches either section.
- **undecided**: otherwise, including a T486 match of both sections alone.
- **control-failed**: the gate fails.

## Strength of the rho leg

Share of all rankings of n glyphs that reach rho >= .6 against a fixed one
(`scripts/t1778_chance.py`, no data):

| shared glyphs | share |
|---:|---:|
| 5 | .175 |
| 6 | .121 |
| 7 | .083 |
| 8 | .057 |
| 9 | .048 |

ZL3b has 6 eligible glyphs in A and 9 in B, so A's ranking test is weak. A
single section match is not strong evidence. J narrows it, but its chance rate
depends on the set sizes and is not computed here.

## Carried over from T1774

T213 and T333 weight a word's first glyph by the Voynich's own junction counts.
T213 also takes the Voynich's word stems, so a match in its in-word glyphs can
be inherited.

## Runs

Python 3.14, standard library only, at most 2 processes at nice 10. The whole
chain runs twice and the outputs must be byte-identical.
