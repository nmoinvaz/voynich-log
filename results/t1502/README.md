# T1502: recount of T053

**Verdict: supported.** All 86 deciding checks match to the printed digit under the reviewed code's
conventions. The call "refuted" follows under T053's rule.

| Text | Pairs | Median | Min | Max |
|---|---:|---:|---:|---:|
| Bathing B | 1 | .0041 | .0041 | .0041 |
| Stars B | 3 | .0053 | .0018 | .0065 |
| Timm generator | 3 | .0068 | .0063 | .0116 |
| 12 books (medians) | 7 each | .0032 to .0127 | .0023 (lowest) | .0262 (highest) |

The logged loader deletes text inside {} and is also the committed one (chant_match.py has one
commit). With the braces kept: Bathing B .0040, Stars B .0049 (.0023 to .0062). The call is the same.

## Blind pass

blind.csv was committed before the reviewed code was read. The reports and task rows do not define
the distance, so the blind pass guessed one. It matched 15/15 pair counts and 0/45 distances.
Only the two scripts' module docstrings were read before it; they add nothing on the distance.

## Note on the rule

The rule needs a Voynich median below every language chunk (under .0023) and inside Timm's range
(.0063 to .0116). These cannot both hold. Once the controls came out this way, no Voynich value
could have passed. The "refuted" reproduces, but it rests on Timm's chunks not being more alike than
book chunks, not on the Voynich values alone.

Stars B has 3 pairs and Bathing B 1. Moving the dropped remainder to the start takes their medians
to .0029 and .0028 (exploratory, variants.csv).

## Runs

    nice -n 10 python3 -B -s scripts/t1502_blind.py ~/Source/voynich-log/dl <timm> > results/t1502/blind.csv
    nice -n 10 python3 -B -s scripts/t1502_recount.py ~/Source/voynich-log/dl <timm> <scratch>/run1
    nice -n 10 python3 -B -s scripts/t1502_recount.py ~/Source/voynich-log/dl <timm> <scratch>/run2
    diff -r <scratch>/run1 <scratch>/run2

<timm> is ~/Source/voynich-research/voynich_phase6/data/timm_generated_text.txt. All exited 0 and the
two runs are identical. No value depends on set order. Python standard library only; the reviewed
scripts (which use numpy) were not run.

## Unstated steps

See unstated.csv. Each variant changes one convention.

## Text slips

- results/t053.md:1: the report does not define the distance or how chunks and sections are cut.
- tasks.csv:54: the plan says Psalms/Genesis; the report and F047 use Genesis, Psalms, Isaiah and
  Jeremiah. The result is the same either way.
- scripts/t053_chunks.py:19: "EZK" matches no book (the files use EZE), so Ezekiel is silently absent.
- findings.csv:48: the remark on the earlier Bible halves is not something T053 computes.
