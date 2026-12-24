# T1768: the same letter pairs across the space as inside words (issue #1374)

**Verdict: supported.** 2 of 78 counted languages reach rho .40, and the rule allows at most 2. No
grammar tried reaches the Voynich's stream under this rule. The margin is one language.

![rho of every text against its start share](t1768.svg)

## Deciding values

| Value | Result | Bar | Outcome |
|---|---:|---:|---|
| Re-cut Dutch, rho | +.997 | at least .40 in 4 of 5 | pass |
| Re-cut English, rho | +.996 | | pass |
| Re-cut French, rho | +.995 | | pass |
| Re-cut German, rho | +.994 | | pass |
| Re-cut Spanish, rho | +.991 | | pass |
| Counted languages | 78 | at least 60 | pass |
| Texts under 30 qualifying pairs | 0 | left out if any | none |
| Counted languages at or above .40 | 2 | 2 or fewer: supported; 8 or more: refuted | supported |

The two that reach the bar, and the next one:

| Language | Qualifying pairs | rho |
|---|---:|---:|
| Malagasy | 182 | +.489 |
| Barasana-NT | 170 | +.410 |
| Dinka-NT | 286 | +.380 |

Barasana is .010 above the bar and Dinka .020 below it. One more language at .40 would have given
mixed.

## Not deciding

| Text | Qualifying pairs | rho |
|---|---:|---:|
| Voynich ZL A | 33 | +.742 |
| Voynich ZL B | 45 | +.679 |
| Voynich IT2a A | 31 | +.751 |
| Voynich IT2a B | 45 | +.666 |
| Highest counted language | 182 | +.489 |
| Median counted language | | +.106 |
| Coptic-NT | 389 | +.138 |
| Latin | 327 | +.111 |

- No text reaches the lowest Voynich value, +.666.
- Coptic-NT and Latin match the exploratory +.14 and +.11 in the issue.
- The Voynich values are above F062's +.46 (A) and +.62 (B). This measure differs from T066's, which
  asked for an expected count of 20 across the space only, added nothing to the inside counts and
  logged its values with a loader that deleted braced letters.
- The Voynich has 31 to 45 qualifying pairs, close to the 30 a language needs to be counted. The
  counted languages have 56 to 675. Its rho rests on fewer cells than almost any of theirs.
- rho against T1767's start share F, over the 78 counted languages: -.049. F was computed here from
  issue #1373's words.

All texts, ranked, are in `score.md`. Counts are in `gate.md`.

## Commands

Run from the repository root.

| Command | Exit | Note |
|---|---:|---|
| `cargo build --release` in `solver/` (73d38a1c) | 0 | standing rule; no script here calls it |
| `scripts/t1768_run.sh gate`, first try | 1 | stopped at import, before any value |
| `scripts/t1768_run.sh gate` | 0 | seeds 0 and 1, json and md byte-identical |
| `scripts/t1768_run.sh score` | 0 | seeds 0 and 1, json and md byte-identical |
| `python3.14 -B -s scripts/t1768_graph.py` | 0 | writes `t1768.svg` |

The first gate run failed because shared modules read paths from the command line when imported.
9682596f sets them. No rule, bar or statistic changed.

## What the plan got wrong

Nothing that changes a value or the verdict. Two points to read it by:

- Latin and Syriac-NT have no full stops, so each is one sentence, as the plan allowed. Latin is not
  counted. Syriac-NT is counted, at +.096.
- Vietnamese-tok was left out and never scored. T402's code would have kept it. It is a tokenized copy
  of Vietnamese, which reads -.037.

## Order of commits

| Commit | What it fixes |
|---|---|
| 7f35619f | plan and gate script |
| 9682596f | import paths |
| 127aa83b | control, pair counts and language list, before any language rho |
| 31518cfc | score script, before its run |
