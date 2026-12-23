# T1258: recount of T701

**Verdict: refuted by the letter of the fixed rule, on one minor value. T701's result itself
reproduces.** Every exact count matches, as do all observed totals, expected counts, O/E, p values,
gate labels and hand verdicts, in ZL3b and IT2a.

## The failing case

results/t701/t701.md:75, IT2a, group 1|P, column False: T701 has 1 of 20, the recount 0 of 20. The
tolerance fixed in plan.md is 0.93. The same 47 paragraphs are pool *|P (t701.md:88), and t701.md:139
quotes the count, so checks.csv has three failing rows for this one value.

This is a weak failure. The false-positive rate in that group is 0.0048, so 20 fresh shuffles give at
least one false call about 9% of the time. A 3 standard error band is too tight for so rare a count.
Post hoc (scripts/t1258_posthoc.py, posthoc.txt): T701's seed 701 gives 1 of 20, and 93 of 1,000
further batches of 20 have a false call. The count does not enter the gate or any hand verdict. The
tolerance was not changed after seeing the result.

## Headline numbers (ZL3b)

| Group | Observed | Expected | O/E | p, T701 | p, recount |
|---|---:|---:|---:|---:|---:|
| 1\|H | 239 | 174.4 | 1.371 | .0001 | .0001 |
| 1\|P | 38 | 26.8 | 1.420 | .0001 | .0001 |
| 2\|B | 158 | 105.2 | 1.502 | .0001 | .0001 |
| 2\|H | 31 | 22.0 | 1.411 | .0006 | .0005 |
| 3\|S | 116 | 99.3 | 1.168 | .0002 | .0001 |

Hand 1 and hand 2 are across sections and hand 3 is untestable, in both readings.

## Text slips

Both are in results/t701/t701.md and repeated in results/t701/notes.md.

1. t701.md:135, notes.md:5 call 2|H (hand 2 herbal) "the group with the fewest lines". It has 254
   lines. 1|P has 224, as T701's own plan.md says.
2. t701.md:139, notes.md:9 say 1 in 20 at p < .01 happens "about 2% by chance". The chance is 16.5%
   for exactly one and 18.2% for one or more. The false call in 1|P is not unusual.

checks.csv marks these two rows `no`. Of 611 rows, 606 pass: the 5 failures are these two and the
three rows of the case above.

## What ran

Python 3.14.5, standard library, one process at nice 10, from the repository root.

| Command | Exit |
|---|---:|
| `python3 -B scripts/t1258_recount.py results/t1258/first.json` (at commit e33b746e) | 0 |
| `python3 -B scripts/t1258_recount.py results/t1258/recount.json reviewed` | 0 |
| the same again into a scratch file, then `cmp` | 0, identical |
| `python3 -B scripts/t1258_unstated.py results/t1258/unstated.csv` | 0 |
| `python3 -B scripts/t1258_checks.py results/t1258/checks.csv` | 0 |
| `python3 -B scripts/t1258_posthoc.py` | 0 |

The checks were also written twice and compared byte for byte.

## Order of work

plan.md (e6d480c3) and the first pass (e33b746e) were pushed before any T701 script was opened.
The first pass used the most natural parse and did not match: 1|H gave 243/177.5 against 239/174.4,
2|B 87 paragraphs against 89, and all ZL pairs 667/484.1 against 647/472.21. Its verdicts per hand
were the same. The differences come from the unstated steps below.

## Unstated steps

unstated.csv lists them with the effect of changing each one alone. The ones that move counts:

- only pages with a Currier language `$L` are read;
- a line's opening is taken from its first word made only of a-z, so a first word with `?`, `@` or
  an apostrophe is skipped;
- a comma splits words;
- an `@` locus starts a paragraph;
- the rosettes page fRos is left out.

The plant's procedure is also unstated. A plant counts only if it reaches its target, one swap at a
time without overshooting.

## Notes on scope

- T701's history on runs/i304-t701 shows plan (6e7041da), gate (b1d50447), then scores (cc03a552),
  as F780 says.
- F780's "rerun here: score files identical" was not rerun; T1098 covers a replay.
- F780's "all five hand groups 20/20" holds for ZL3b. In IT2a 1|P detected 18 of 20 (T701) and
  17 of 20 (recount).
