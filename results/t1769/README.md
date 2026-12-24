# T1769 (#1375): word starts on shared stems, against chance

**Verdict: supported.** Both transcriptions have a larger excess of start families over chance than any of the 78 counted
languages.

The excess measures distance from independent random letters. It does not show that the Voynich's starts are prefixes or
grammar. See "What this does not show".

![Start share of every text against its chance level](t1769.svg)

## Deciding values

E_start is the start share F minus the mean F of 20 random-string surrogates. F is the share of eligible word types
(2+ tokens, 4+ letters) that are still a type with the first 1 or 2 letters cut off.

| Value | Result | Bar | Met |
|---|---:|---|---|
| E_start ZL3b | +0.7677 | above +0.4731 (Shona) for supported | yes |
| E_start IT2a | +0.7634 | above +0.4731 (Shona) for supported | yes |
| Counted languages above both | 0 | at least 5 for refuted | no |

## Gate and controls

| Check | Value | Bar | Result |
|---|---:|---|---|
| Counted languages with 30,000 tokens | 78 | at least 60 | pass |
| Positive control: planted Latin, E_start | +0.6154 | above +0.4731 | pass |
| Negative control: random-string Latin, E_start | -0.0045 | within .02 of 0 | pass |

## The positive control was unpassable as first written

The issue joined one prefix to each Latin word type, fixed per type. That leaves no bare stem in the text, and F counts
a word only when its stripped form is a word too. On made-up words F fell from .502 to .000.

The coordinator approved a replacement before any corpus value: each Latin token is left bare or takes p, t, n, pa or ta,
1/6 each, seed 1769. The bar did not change. `plan.md` records it.

## Reported, not deciding

| Text | F | Chance F | E_start | E_end | E_start - E_end |
|---|---:|---:|---:|---:|---:|
| ZL3b | 0.9093 | 0.1415 | +0.7677 | +0.3562 | +0.4115 |
| IT2a | 0.9064 | 0.1430 | +0.7634 | +0.3498 | +0.4136 |
| Shona | 0.4846 | 0.0115 | +0.4731 | +0.0479 | +0.4252 |
| Coptic-NT | 0.3953 | 0.0201 | +0.3752 | +0.0848 | +0.2904 |
| Latin | 0.0932 | 0.0179 | +0.0753 | +0.2244 | -0.1490 |

- At the word end the Voynich is inside the language range: 18 counted languages have a larger E_end.
- On E_start minus E_end, Shona (+0.4252) is above both transcriptions. No other counted language is.
- Coptic-NT's E_start is below the largest counted language's, so leaving it out changes nothing. Latin's is far below.

## What this does not show

- The surrogates keep word lengths, counts and letter frequencies, but not letter order. Any tight rule on which glyph
  follows which makes stripped words more likely to be words. That raises E at both ends. This test cannot separate it
  from prefixing.
- F asks the stripped string to be a type. Two words that share a stem with different starts, neither bare, do not count.
- The languages are Bible translations, and related ones are not independent. "Any grammar" here means these 78.

A surrogate that also keeps letter pairs would test the first point. It was not run.

## Commands

Run from the repository root. `dl/` is read from the main checkout.

| Command | Exit |
|---|---:|
| `sh scripts/t1769_run.sh gate results/t1769` | 0 |
| `sh scripts/t1769_run.sh control results/t1769` | 0 |
| `sh scripts/t1769_run.sh score results/t1769` | 0 |
| `sh scripts/t1769_twice.sh <scratch>` | 0 |
| `python3.14 -B -s scripts/t1769_plot.py` | 0 |
| `python3.14 -B -s scripts/t1769_ranks.py > results/t1769/ranks.txt` | 0 |

The second run used `PYTHONHASHSEED=1`, the first 0. All six `.md` and `.json` outputs are byte-identical
(`twice.exit`). No value depends on set order, so seeds 2 to 4 were not run.

Full per-text values are in `score.md`.
