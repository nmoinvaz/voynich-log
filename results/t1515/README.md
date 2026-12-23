# T1515: independent recount of T214

**Verdict: supported.** All 57 deciding values in results/t214.md and F212 match exactly, ZL and F212's IT claim. The share of chol-run pairs with a common neighbor is 2.54%, not below the 1% bar, so the call follows.

The reader that judges is the current one, which keeps brace letters. The logged values reproduce under it, not under a reader that deletes them.

| Value (ZL, reviewed convention) | T214 | Recount |
|---|---:|---:|
| chol runs | 354 | 354 |
| Pairs on different lines | 62,450 | 62,450 |
| Share any neighbor | 2.5% | 2.54% |
| Opposite sides | 0.9% | 0.94% |
| cthaiin expected, A | 0.57 | 0.57 |
| cthaiin expected, all | 0.25 | 0.25 |
| Same-leaf chance | 35% | 35% |

## Order

plan.md, then the blind pass (scripts/t1515_recount.py, blind.txt), each committed and pushed before any reviewed code was read. Before that, only results/t214.md, the task row, F212, the issue and the docstring of scripts/t214_chol.py were read. The docstring was needed because the report and row name no transcription or reader.

The blind pass read every locus and did not match: 371 runs, 68,602 pairs, 2.4% and 0.9%. F212's triple claim held in both transcriptions. The differences come from the unstated reader (unstated.csv, toggles.csv).

## Commands

    sh scripts/t1515_run.sh ~/Source/voynich-log/dl <out>        exit 0, run twice, outputs cmp equal
    env PYTHONHASHSEED=K python3.14 -B -s scripts/t1515_reviewed.py ~/Source/voynich-log/dl <out>
                                                                 K = 0..4, exit 0, outputs equal
    python3.14 -B -s scripts/t214_chol.py ~/Source/voynich-research x x ~/Source/voynich-log/dl
                                                                 exit 0, after the blind push

No value uses random draws. The reviewed script reads its own ZL copy, which is byte-identical to dl/ivtff/ZL3b-n.txt. Its output equals results/t214.md through line 33.

After the blind pass, t1515_recount.py gained only a main guard, and its output is unchanged. toggles.csv is exploratory.

## Text slips

- results/t214.md:34-36: scripts/t214_chol.py prints nothing for these three lines (Currier A, all text, leaves), and tasks.csv:215 names no other script. They match here under the blind definitions.
- results/t214.md:26 and :35: "chol neighbor slots" means 684 run neighbors in one place and 732 positions beside each chol token in the other. The 48 extra positions hold chol itself.
- results/t214.md:30: the 10 "exact triples" include a run of four (qokedy, f75r.13).
- findings.csv:213: "on the same leaf (f8)" omits leaf 75, the second leaf with both.
- tasks.csv:215: the rule asks for two shares and then applies the 1% bar to "the base rate". The call uses the any-neighbor share (2.5%). The opposite-side share, which is the pattern observed, is 0.9% and under the bar.
