# T1312: independent recount of T322

## Verdict: supported

Every deciding value of T322 matches under the reviewed code's convention (43 of 43). One of 58
checks fails, a non-deciding one: F355's count of P1 lines. T322's own verdict, undecided, also
reproduces in both files. No tolerance was changed.

| ZL3b | n | Same opening | Expected | O/E |
|---|---:|---:|---:|---:|
| Stacked | 3184 | 228 | 415.7 | .55 |
| Displaced | 65 | 7 | 12.8 | .55 |
| All pairs | 3378 | 251 | 447.2 | .56 |

| IT2a | n | Same opening | Expected | O/E |
|---|---:|---:|---:|---:|
| Stacked | 3174 | 216 | 413.1 | .52 |
| Displaced | 66 | 8 | 14.1 | .57 |
| All pairs | 3343 | 239 | 442.7 | .54 |

| Stacked subsets | 5th | 50th | 95th |
|---|---:|---:|---:|
| ZL3b, T322 | .20 | .54 | .96 |
| ZL3b, recount | .2015 | .5354 | .9505 |
| IT2a, T322 | .16 | .51 | .92 |
| IT2a, recount | .1447 | .5171 | .9358 |

## Blind first pass (blind.txt)

It did not reproduce the counts: ZL stacked 3,178 pairs, 215, O/E .50; displaced 64, 9, .65.
The gap comes from unstated steps (unstated.csv). Changing all of them at once in the reviewed
script gives the blind numbers again (variants.csv, all_blind_readings).

## What ran

Python 3.14, standard library, one process at nice 10. Data: ~/Source/voynich-log/dl/ivtff
(SHA-256 in run.txt). Both exited 0; the second script was run twice and cmp found run.txt,
checks.csv and variants.csv identical.

```
nice -n 10 python3.14 -I -B scripts/t1312_recount.py <ivtff>/ZL3b-n.txt <ivtff>/IT2a-n.txt > results/t1312/blind.txt
nice -n 10 python3.14 -I -B scripts/t1312_reviewed.py <ivtff> results/t1312 > results/t1312/run.txt
```

The reviewed script and variants were written after reading scripts/t322_stacked_margin.py, vx.py's
glyph function and the head of scripts/t357_null_audit.py, once the blind pass was pushed.

## Exploratory, seen after the results

These do not bear on the verdict.

- 64 of the 65 displaced ZL pairs have a P1 upper line too (IT2a 65 of 66), on 7 pages. These are
  runs of lines beside a drawing, such as f36v.5 to .14. Such a line may sit directly under the line
  above, at an indented margin. By locus codes, "displaced" does not mean "not stacked", so the
  comparison does not test whether the rule needs stacking. No images or coordinates were checked.
- The opening is taken from the first word made only of a-z. In 58 ZL lines (2 of them P1) this is
  not the line's first glyph. With the first glyph itself, ZL displaced O/E is .68 against .52
  stacked. T322's verdict stays undecided.

## Text slips

1. results/t322_ZL3b-n.md:3 and results/t322_IT2a-n.md:3: "class" is not defined. It is the parity
   of the line's index in the file, which is what keeps an opening from meeting itself.
2. results/t322_ZL3b-n.md:3 and results/t322_IT2a-n.md:3: "same first glyph as the line above" omits
   that unreadable or marked words are skipped.
3. findings.csv:356 (F355): "only 65 P1 lower lines in the manuscript". There are 72 P1 lines; 65
   are the lower line of a counted pair in ZL (66 in IT2a).
4. findings.csv:356 (F355): "as much as stacked lines do, which points to a remembered rule rather
   than a glance" does not follow while the line above is also P1.
