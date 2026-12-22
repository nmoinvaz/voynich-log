# T821 plan: do the nine findings that rest on ZL's drawing gaps alone hold on IT2a's own gaps? (#424)

Correction check, no new hypothesis. Fixed before any IT2a run. Approved by the coordinator with the notes below.

## Wrapper

`scripts/t821_wrap.py MAP DL OUTDIR PRODUCER ARGS...` runs the unedited producer with `runpy`. `builtins.open` and `io.open` answer each read of a named file with another file under `DL/ivtff`. It counts the opens served per name and exits 1 if a mapped name was never opened.

| Map | ZL3b-n.txt answered by | IT2a-n.txt answered by | Use |
|---|---|---|---|
| id | ZL3b-n.txt | itself | reproduction |
| it2a | IT2a-n.txt | itself | rerun |
| exchange | IT2a-n.txt | ZL3b-n.txt | T732, T729: IT2a's pairs and gaps, ZL's words as the other reading |

`scripts/t821_t646.py` runs T646's own child command with the target file swapped (`t646_run.py --child JOB READING TARGET`, reading ZL). `scripts/t821_small.sh` and `scripts/t821_t389.sh` hold the commands. Python runs as `-B -P -s` with PYTHONHASHSEED=0.

## Rules

1. Whole-file swap: IT2a's words and gaps both replace ZL's. ZL's words at IT2a's gaps has no producer and stays held.
2. Reproduce each producer's logged ZL numbers through the id map first. Byte diff of the output where it is deterministic.
3. A finding **holds** if the producer's own rule gives the logged call on IT2a; **differs** if it gives another call; **untestable** if its gate or control fails, or it needs a code change past the reader path.
4. F833, F855: not rerun. T734 and T757 edit ZL's doubtful commas (2,698 in ZL3b, 0 in IT2a), so the variants equal IT2a as read. Reported untestable, no verdict. F790's IT2a panel is the as-read panel and is listed beside.
5. F478: not run on IT2a. IT2a has no uncertain spaces, so the rate the producer measures is 0 everywhere. Untestable by construction.
6. F790: IT2a takes the slot GC2a had in `t646_score.py`, with the same bars. Rows whose job checks ZL's logged counts (t611, t630, t636) cannot run on another file and count as not testable. The GC arm's own gap-flag rows (flags at ZL-or-IT2a loci) are not rerun under these limits; `t442_load.gap_loci` is not edited.
7. F818: `t729_marks.py` prints "0 of 452" as fixed text, not a computed count. If so the finding is untestable here, not holds.
8. F822: exchange map. The pairs are IT2a's own post-stem pairs. GC2a's words are read at them, with ZL's as the other reading. The relabel is in the report.
9. F829: T739 `sweep` and `real` on IT2a's openers. `regate` is not rerun.

## Limits

At most 4 processes at nice 10, threads at 1, PYTHONHASHSEED=0. `findings.csv`, `tasks.csv`, `STRUCTURE.md` untouched.
