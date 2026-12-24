# T1772 (#1378): start families against a baseline that keeps letter order

**Verdict: refuted.** With surrogates that follow each text's first-order letter chain, 10 of the 78 counted languages
have a larger start excess than both transcriptions. The bar for refuted was 5.

The plan's statistic had a ceiling it did not foresee. The Voynich could not have been "supported" under it. See
"What the plan got wrong".

![Start share of every text against its letter-chain level](t1772.svg)

## Deciding values

E2_start is the start share F minus the mean F of 20 chain surrogates. F is the share of eligible word types (2+ tokens,
4+ letters) that are still a type with the first 1 or 2 letters cut off.

| Value | Result | Bar | Met |
|---|---:|---|---|
| E2_start ZL3b | +0.1216 | above +0.3621 (Shona) for supported | no |
| E2_start IT2a | +0.1133 | above +0.3621 (Shona) for supported | no |
| Counted languages above both | 10 | at least 5 for refuted | yes |

The ten are Shona, Xhosa, Zulu, Arabic, Potawatomi, Syriac, Akawaio, Chamorro, Uma and Hebrew.

## Gate and controls

| Check | Value | Bar | Result |
|---|---:|---|---|
| Counted languages with 30,000 tokens | 78 | at least 60 | pass |
| Positive control: planted Latin, E2_start | +0.5665 | above +0.3621 | pass |
| Negative control: Latin's own letter chain, E2_start | -0.0173 | within .02 of 0 | pass |

The negative control passed with little room.

## Against T1769

| Text | E_start, independent letters | E2_start, letter chain | Change |
|---|---:|---:|---:|
| ZL3b | +0.7677 | +0.1216 | -84.2% |
| IT2a | +0.7634 | +0.1133 | -85.2% |
| Shona | +0.4731 | +0.3621 | -23.5% |

The chain alone gives a start share of .79 (ZL3b .7877, IT2a .7932). The observed shares are .9093 and .9064.

## What the plan got wrong

E2_start is a difference of two shares, so it cannot exceed 1 minus the surrogate share.

| Value | ZL3b | IT2a |
|---|---:|---:|
| Surrogate share | .7877 | .7932 |
| Largest E2_start the text could have | +0.2123 | +0.2068 |
| Bar for supported | +0.3621 | +0.3621 |
| Counted languages above that largest value | 3 | 3 |

Even with F = 1, the verdict would have been mixed. "Refuted" still needed a real result: 7 of the 10 languages above
the Voynich are under the ceiling.

The positive control did not catch this. Planted Latin has a surrogate share of .08, far from the Voynich's .79. No
control had a chain as rigid as the Voynich's.

**Second reading, post hoc.** Divide the excess by the room the chain leaves, 1 minus the surrogate share.

| Text | First-order chain | Second-order chain |
|---|---:|---:|
| ZL3b | .573 | .539 |
| IT2a | .548 | .536 |
| Highest counted language (Shona) | .413 | .337 |

No counted language is above either transcription. A rule on this share would have read "supported". It was chosen
after the values were seen and has no control, so it does not change the verdict.

## Reported, not deciding

| Text | E2_start | E2_end | E2_start - E2_end | E2_start, second-order chain |
|---|---:|---:|---:|---:|
| ZL3b | +0.1216 | +0.0935 | +0.0280 | +0.1061 |
| IT2a | +0.1133 | +0.0937 | +0.0195 | +0.1083 |
| Shona | +0.3621 | -0.0246 | +0.3867 | +0.2616 |
| Coptic-NT | +0.2869 | -0.0164 | +0.3032 | +0.1749 |
| Latin | +0.0087 | +0.1802 | -0.1716 | -0.0830 |

- With the second-order chain, only 4 counted languages are above both (Shona, Xhosa, Zulu, Potawatomi). The same rule
  would read mixed.
- On E2_end, 50 counted languages are above both transcriptions. On E2_start minus E2_end, 15 are.
- The Voynich surrogates needed about 3 redraws per type to keep strings distinct, as T1769 required. No types merged.
  The effect of that rule on the surrogate share was not measured.
- With the first-order chain, fallback draws after 1,000 walks of the wrong length were at most 0.7% of type draws in any
  text.

## What this does not show

- It does not show that glyph order rather than word building made the families. A chain fitted to a text learns part of
  that text's own prefixing.
- F asks the stripped string to be a type. Two words that share a stem with different starts, neither bare, do not count.
- The languages are Bible translations, and related ones are not independent.

## Commands

Run from the repository root. `dl/` is read from the main checkout.

| Command | Exit |
|---|---:|
| `sh scripts/t1772_run.sh gate results/t1772 <scratch>/parts` | 0 |
| `sh scripts/t1772_run.sh control results/t1772 <scratch>/parts` | 0 |
| `sh scripts/t1772_run.sh score results/t1772 <scratch>/parts` | 0 |
| `sh scripts/t1772_twice.sh <scratch>` | 0 |
| `python3.14 -B -s scripts/t1772_ranks.py > results/t1772/ranks.txt` | 0 |
| `python3.14 -B -s scripts/t1772_plot.py` | 0 |

The control step runs `t1772.py part 0` and `part 1` side by side, then `t1772.py control`. All three exited 0.

The first runs used `PYTHONHASHSEED=0`, the second 1. All six `.md` and `.json` outputs are byte-identical
(`twice.exit`). No value depends on set order, so seeds 2 to 4 were not run.

The gate was run twice before its commit, to correct the task number in its heading.

Full per-text values are in `score.md`.
