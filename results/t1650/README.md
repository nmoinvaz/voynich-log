# T1650: does Currier A's scribe change habit through the paragraph, beyond the display line?

Issue #1253. Verdict under [the plan](plan.md): **control-failed**, at the power precheck.

Currier A is too small for this test. With the twins re-listed in A, only `ch/sh` has 5 twin pairs, and it
gives 792 twin rows in IT2a. The forecast standard error of b_c is .054, so a real +.10 build-up would be
seen less than half the time. No copy was planted and no b_r or b_c of the real text was computed.

This says nothing about whether the build-up is there.

## Deciding values (IT2a)

| Value | Bar | Observed | Result |
|---|---|---|---|
| Forecast share of planted +.10 copies excluding 0 | at least 95% | 46.0% | **fails** |
| Forecast SE of b_c (the same gate) | at most .0277 | .0538 | fails |
| Twin rows needed for that SE | 2,980 | 792 | short |
| Twin pairs, `ch/sh` | at least 5 | 5 | pooled |
| Twin pairs, `o/qo` | at least 5 | 1 | left out |
| Twin pairs, `t/k` | at least 5 | 0 | left out |
| Positive control | at least 18 of 20 | not run | stopped at the precheck |
| b_c and its interval | above 0 for `supported` | not computed | |

The issue also asks for b_r, b_c per pair and the fit with first lines kept. The stop rule comes first, so
none of them was computed.

GC2a (exploratory) is the same: 818 twin rows, SE .052, 47.9%.

## Power under other readings

![Forecast power per reading](power.svg)

All from type counts. None decides, and none reaches 95%. Full table: [forecast.md](forecast.md).

| Reading | IT2a rows | IT2a share | GC2a rows | GC2a share |
|---|---:|---:|---:|---:|
| the rule | 792 | 46.0% | 818 | 47.9% |
| floor of 5 twin pairs ignored | 859 | 48.1% | 949 | 52.0% |
| twins listed with first lines on | 925 | 51.0% | 965 | 53.3% |
| first lines kept | 1,098 | 53.8% | 1,132 | 55.8% |
| first lines kept, floor ignored | 1,237 | 58.1% | 1,282 | 60.3% |
| T1642's twin lists, not re-listed in A | 2,358 | 86.8% | 2,589 | 90.6% |

The last row is against the rule and was added after the plan. It shows what starves the test: the
30-token floor applied to A alone. Even without it the gate fails.

## Limits

- The forecast ignores clustering within paragraphs, so it is likely optimistic.
- Only `ch/sh` would have been pooled. A verdict could not have covered `o` or `t`.

## What the plan got wrong

1. **IT2a was not unseen in A.** The plan, following the issue, says T1642 computed no Currier A value in
   IT2a. It did: [T1642's score](../t1642/score.md) has IT2a Currier A rows, with first lines kept.
   - As the issue has it: IT2a is blind and can decide.
   - As the record has it: only the fit without first lines is new in IT2a A. The pooled b_c with first
     lines kept is known there (+.163, +.096 to +.229, T1642's own twin lists).
   - The verdict is `control-failed` under both, since no IT2a value was computed here.
2. **"No other reading gives more than 60.3%."** True of the readings listed when the plan was pushed. The
   row added afterward reaches 86.8% in IT2a and 90.6% in GC2a.

## Commands

Python 3.14, standard library, `nice -n 10`, one process.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1650_main.py check` | 0 |
| `python3.14 -I -B scripts/t1650_main.py pairs <dl>` | 0 |
| `python3.14 -I -B scripts/t1650_main.py forecast <dl>` | 0 |
| `bash scripts/t1650_repeat.sh <dl> <scratch>` | 0 |
| `python3.14 -I -B scripts/t1650_graph.py` | 0 |

The repeat remade the pair lists and the forecast under `PYTHONHASHSEED` 0 to 4. All four files matched
byte for byte in every seed ([repeat.log](repeat.log)).
