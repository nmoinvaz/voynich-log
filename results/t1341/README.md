# T1341 · Recount of T644: supported

All 34 deciding checks pass under the reviewed code's parse conventions. The 160 other values from
tables.md also pass. Both readings give the immediate-neighbor call.

| Reading | D1 | D2 | D3 | Orientation p | Block p | Block draws reaching D | Exact block p |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL3b | 40 | -1 | 3 | 2.0e-6 | .0004 | 1 | 2.8e-5 |
| IT2a | 39 | -1 | -1 | 1.3e-6 | .0002 | 0 | 2.4e-5 |

- Block values use my own draws. T644 has .0002 and 0 of 5,000 in both. In its draw order, rebuilt
  here, I get the same.
- Largest exact block p without one page: .00013 (ZL3b), .00012 (IT2a). Without one quire: .00053,
  .00047.
- Ordered plants are called 20/20 and drift controls 0/20 in both readings.
- Drift reaches a mean D of 14.0 (ZL3b) and 12.9 (IT2a) in my draws, against 14.1 and 12.8.

[Plan](plan.md) · [Checks](checks.csv) · [Unstated steps](unstated.csv)

## The exact counts depend on the line reader

The first pass, from the plan alone, did not reproduce the counts.

| Reading | D1 | D2 | D3 | F |
|---|---:|---:|---:|---:|
| ZL3b, first pass | 39 | -2 | 1 | 64 |
| ZL3b, reviewed reader | 40 | -1 | 3 | 63 |
| IT2a, first pass | 39 | -2 | -1 | 62 |
| IT2a, reviewed reader | 39 | -1 | -1 | 62 |

One convention causes the gap. The reader classes a line by its first word spelled only in a-z.
A line opening `qo'ky` or `{ch'}otchy` is therefore classed by a later word. This changes 29 ZL
lines and 8 IT2a lines. T644's plan and report do not state it.

The call does not depend on it. The first pass also gives immediate-neighbor in both readings.
Its largest ZL block p without one quire was .0012 in my draws, above .001. The exact value there
is .00075.

## Unstated steps

| Step taken from the code | Effect |
|---|---|
| Class from the first a-z word | Decides D and F, above |
| fRos left out | ZL pair totals |
| `@` locus starts a paragraph | Pair totals |
| `<$>` does not end a paragraph | None with the others on |
| `<~>` joins words | None |
| A paragraphs before B | Draw order |
| Null draws per paragraph, block then free | Draw values only |
| Drift grid: all shuffles, then all keys | Draw values only |

[unstated.csv](unstated.csv) has file lines and sizes.

## Text slips

1. findings.csv:728 says shuffling within blocks of three "never reaches" the observed D. It can.
   The exact probability is 2.8e-5 (ZL3b) and 2.4e-5 (IT2a). "Not reached in 5,000 draws" is what
   was shown.
2. results/t644/tables.md:55 and :63 name f1r as the page whose removal gives the largest block p.
   All 196 omissions give 1/5,001, so it is a tie.

Outside T644's files: #944 calls F725 T643's finding. F725 belongs to T002; T643's row names F718.

## Independence

- Before the first pass I read the allowed T644 files, and also T643's tasks.csv row and the
  findings.csv row F725.
- Memory notes from earlier recounts on this machine (T586, T375, T635) describe how shared line
  readers parse IVTFF. I had read them. The first pass does not use them.
- I do not remember T644's code.
- I opened T644's code, T643's scripts and the shared loaders after pushing the first-pass counts
  (1207787d).
- #253 was read after that too, to confirm that the drift control change was decided before scoring.

"rerun here: tables identical, the separate audit agrees" in F727 was not checked. I did not run
T644's scripts.

Run on the Mac mini with Python 3.14, not on the runner #944 names.

## Commands

From the worktree, standard library only:

```sh
D=~/Source/voynich-log/dl/ivtff
nice -n 10 python3.14 -I -B scripts/t1341_count.py $D results/t1341/first/values.json   # exit 0
nice -n 10 python3.14 -I -B scripts/t1341_reviewed.py $D results/t1341                  # exit 0
python3.14 -I -B scripts/t1341_checks.py results/t1341 results/t1341                    # exit 0
```

Each stage ran twice. `cmp` found values.json (both), effects.json, stream.json and checks.csv
identical.
