# T1374: recount of T142 and T146 (#977)

## Verdict: supported

All 74 deciding rows match exactly, and the three calls follow (A undecided, B refuted, T146
refuted). This holds under the reviewed code's convention with the loader as it ran when T142 and
T146 were logged: letters inside `{...}` deleted.

| Reading | Rows failing | T142 A | T142 B | -am share | -ol/-or share |
|---|---:|---|---|---:|---:|
| Reviewed convention, logged loader (deciding) | 0 | undecided | refuted | 47.1% | 52.3% |
| Reviewed convention, committed loader | 5 | undecided | refuted | 47.1% | 52.3% |
| Blind primary parse | 22 | undecided | refuted | 46.2% | 52.0% |

T146 is refuted in every reading computed, the variants in counts.json included.

## Committed loader

The committed `zl_lines` keeps brace letters, so today's t142_143.py no longer prints two A rows of
results/t142_143.md. T146's numbers are the same under both loaders.

| Row | Logged | Committed loader |
|---|---|---|
| A cthy other count, share, ratio | 23, 1.7%, 0.74 | 22, 1.7%, 0.77 |
| A chor other count, share, ratio | 3, 0.2%, 5.65 | 4, 0.3%, 4.24 |

The script run both ways is in t142_discard.md and t142_current.md.

## Blind pass

Counts were committed and pushed in 90a4236d before any reviewed script was opened. 22 rows failed
(checks_blind.csv). The paragraph-final counts already matched. The misses were in other line ends
and in the T146 stems, and all come from the steps below.

## Unstated steps

Neither report nor task row states these. "Rows failing" is the number of deciding rows lost if
that one step is taken the other way. The values are in unstated.csv.

| Step | Reviewed code | Other way | Rows failing |
|---|---|---|---:|
| Letters inside `{...}` | deleted (logged loader) | kept | 5 |
| Words not wholly a-z | dropped, so the word before ends the line | kept | 15 |
| fRos | left out by the page-name pattern | kept as a B page | 11 |
| `<~>` | removed, joining two words | word break | 0 |
| T146 line-final | paragraph ends included | excluded | 8 |
| T146 bare `am`, `ol`, `or` | no stem | empty stem | 8 |

No other way changes a call.

## Cross-check

loader.txt: the reviewed loader, both ways, gives the same lines as this recount's parser (4,024
logged, 4,023 committed), and the reviewed `t146()` returns the logged tuple.

## Text slips

None changes a number or a call.

1. results/t093_094_145_146_148.md:37 prints the function's return tuple under the T146 table.
2. tasks.csv:147 (T146) speaks of "-am at crowded line ends". The code takes every line end,
   paragraph ends included (scripts/t093_094_145_146_148.py:132).
3. tasks.csv:147 gives a rule for "same-ending-like" only. F156's "refuted" reads it as not met.

The steps above sit at scripts/t130_133.py:13 and :15 (page names), :19 (braces), :20 (a-z words),
and scripts/t093_094_145_146_148.py:132 (line-final) and :134 (non-empty stem).

## Exposure

Earlier tasks had me read t201_205.py, t156_161.py, t162_169.py, t184_192.py and vx.py. vx.py is an
import of the T146 script; the others belong to other tasks. I did not open it in this task before
the blind push, and I recalled nothing of T142's or T146's code.

## Commands

Run from the repo root on the Mac mini, not the issue's surface-laptop-4. `R=~/Source/voynich-research`,
`DL=~/Source/voynich-log/dl`, `WORK` an empty directory. Every command is prefixed
`nice -n 10 python3.14 -I -B`.

| Command | Exit |
|---|---:|
| `scripts/t1374_recount.py > results/t1374/run1.txt` | 0 |
| the same again, then `cmp` of stdout and every written file with the first run (identical) | 0 |
| `scripts/t1374_loader.py $R $DL/bible $WORK $DL > results/t1374/loader.txt`, twice, identical | 0 |
| `scripts/t796_rerun.py $R $DL/bible $DL discard t142_143 > results/t1374/t142_discard.md` | 0 |
| `scripts/t796_rerun.py $R $DL/bible $DL current t142_143 > results/t1374/t142_current.md` | 0 |

Data: dl/ivtff/ZL3b-n.txt, byte-identical to the copy the reviewed scripts read.
