# T1774: do the junction generators make a space that carries memory like a glyph?

**Verdict: supported.** T213 model 3 and T333 pass both A and B, at every
statistic seed. No other model passes both.

The pass is weak evidence. Both passers weight the first glyph by the Voynich's
own junction counts, and their in-word memory is below the Voynich's, which
helps S. No model was run with the junction off.

![S against U_space ratio](space_memory.svg)

## Gate (passed)

| test | bar | value at seeds 1774 to 1778 | verdict |
|---|---|---|---|
| Latin, e as space: S | >= .25 | .35 at all five | pass |
| Latin: S | <= .17 | .00 at all five | pass |
| ZL3b A: U_space | .040 ± .01 | .037 to .040 | pass |
| ZL3b B: U_space | .078 ± .01 | .077 to .080 | pass |

The explore script still prints explore.md's values (explore_rerun.md).

## Deciding values

Medians of five statistic seeds. ✗ marks a value that misses its bar. Bars:
S >= .25 with at least 5 eligible glyphs, U_space between half and twice
ZL3b's, cv <= .40.

| model | section | S | eligible | U_space | U_space / ZL3b | cv | words | passes |
|---|---|---:|---:|---:|---:|---:|---:|---|
| Voynich ZL3b | A | 0.33 | 6 | 0.0393 | 1.00 | 0.39 | 11,194 | - |
| Voynich ZL3b | B | 0.67 | 9 | 0.0783 | 1.00 | 0.35 | 22,996 | - |
| T213 | A | 0.62 | 8 | 0.0506 | 1.29 | 0.34 | 11,194 | yes |
| T213 | B | 0.56 | 9 | 0.0445 | 0.57 | 0.35 | 22,996 | yes |
| T333 | A | 0.43 | 7 | 0.0559 | 1.42 | 0.32 | 11,194 | yes |
| T333 | B | 0.56 | 9 | 0.0669 | 0.85 | 0.33 | 22,996 | yes |
| T335 | A | 0.17 ✗ | 6 | 0.0383 | 0.97 | 0.36 | 11,194 | no |
| T335 | B | 0.67 | 9 | 0.0761 | 0.97 | 0.34 | 22,996 | yes |
| T466 | A | 0.29 | 7 | 0.0351 | 0.89 | 0.31 | 11,194 | yes |
| T466 | B | 0.22 ✗ | 9 | 0.0356 ✗ | 0.45 | 0.31 | 22,996 | no |
| T467 | A | 0.17 ✗ | 6 | 0.0492 | 1.25 | 0.43 ✗ | 11,194 | no |
| T467 | B | 0.57 | 7 | 0.0698 | 0.89 | 0.39 | 22,996 | yes |
| T486 | A | 0.50 | 6 | 0.0624 | 1.59 | 0.44 ✗ | 11,194 | no |
| T486 | B | 0.62 | 8 | 0.0447 | 0.57 | 0.40 | 22,996 | yes |
| T530 | A | 0.14 ✗ | 7 | 0.0336 | 0.85 | 0.40 | 11,194 | no |
| T530 | B | 0.20 ✗ | 10 | 0.0692 | 0.88 | 0.39 | 22,996 | no |
| T544 | A | 0.38 | 8 | 0.0638 | 1.62 | 0.53 ✗ | 11,207 | no |
| T544 | B | 0.36 | 11 | 0.0923 | 1.18 | 0.52 ✗ | 23,023 | no |
| T546 | A | 0.17 ✗ | 6 | 0.0608 | 1.55 | 0.51 ✗ | 11,229 | no |
| T546 | B | 0.20 ✗ | 10 | 0.0802 | 1.02 | 0.49 ✗ | 23,072 | no |

All nine models ran. No text was short of its section's word count.

## Reading the pass

- **U_space is read in.** Both passers weight a word's first glyph by the
  Voynich's own last-glyph to first-glyph counts (`edge_ratio`). Their U_space
  is not an independent match.
- **Word forms are borrowed.** T213 takes its word stems from the Voynich, so
  its cv and much of its in-word chain come from the target.
- **S is one-sided.** Median in-word glyph U is .042 and .037 in T213 and .069
  and .047 in T333, against ZL3b's .096 and .054. Weaker memory inside words
  raises S. T213 A has S .62 against ZL3b's .33: its space carries more than
  its median glyph, and the Voynich's A space does not.
- **Few glyphs.** S rests on 6 to 11 eligible glyphs. ZL3b A's .33 is 2 of 6.
- **Charts drawn up in advance** (no junction counts) pass one section each:
  T466 passes A and T486 passes B. T486 A meets the S and U_space bars and
  fails only cv (.44).

## Reproduction

| model | check | result |
|---|---|---|
| T466, T467, T486, T530, T544, T546 | saved lines | byte-identical, A and B |
| T213 | edge, types | +.128, +.116; 3,643, 4,004, as reported |
| T333 | scorecard misses, seed 7 | A 8, B 3, as reported |
| T335 | scorecard misses, seed 7 | A 5, B 6, as reported |

Each of the 18 texts is identical under PYTHONHASHSEED 0 to 4.

Statistic seeds change no verdict. One section flips at one seed: T530 A passes
at 1776 alone (2 of 7). T530 B fails at every seed, so T530 still passes only
one section there.

## Commands

| command | exit |
|---|---:|
| `python3.14 -B -s scripts/t1774_gate.py` | 0 |
| `python3.14 -B -s scripts/t1774_explore.py "$PWD" <timm_text> <naibbe_text> > results/t1774/explore_rerun.md` | 0 |
| `PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1774_chain.py <scratch>` | 0 |
| `PYTHONHASHSEED=4 nice -n 10 python3.14 -B -s scripts/t1774_chain.py <scratch>` | 0 |

The two chain runs give byte-identical outputs.

## Where the plan was wrong

The plan calls the T333 and T335 check "core misses". The values are scorecard
misses (of 18). No bar or value changes.

## Files

- plan.md: rule, controls, models.
- gate.md, gate.json: controls at each seed.
- gen.json: every regeneration, with SHA-256.
- score.md, score.json: values at each seed.
- texts/: T213, T333 and T335 texts. The other models' texts are already saved
  under their own results folders.
