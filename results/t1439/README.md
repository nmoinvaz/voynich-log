# T1439: independent recount of T275

**Verdict: supported.** Under the reviewed code's conventions every deciding row passes (80 of
80). 79 match to the last printed digit; the other is a text slip in F277. The control outcome
(FAIL, MULTI not scale-free) and the three "no" calls follow.

One limit: the Voynich "not scale-free" call depends on the pair-draw seed, which T275 does not
state. With seed 4 (the code's) it is "no". 63 of 200 other seeds give "yes", as does the fresh
seed 1439. T275 gives no verdict on that call, since its controls failed. ONE and MULTI are "no"
at all 200 seeds, so the control failure does not depend on the seed.

## Values (committed loader, seed 4)

| Text | 24 | 48 | 96 | 192 | 384 | 768 | 1536 | 3072 | 6144 | 12288 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Voynich B | 1.11 | 1.23 | 1.29 | 1.39 | 1.46 | 1.55 | 1.60 | 1.58 | 1.74 | 1.72 |
| ONE | 1.03 | 1.08 | 1.14 | 1.16 | 1.20 | 1.17 | 1.22 | 1.18 | 1.20 | 1.14 |
| MULTI | 1.04 | 1.04 | 1.08 | 1.07 | 1.11 | 1.12 | 1.14 | 1.15 | 1.22 | 1.13 |

Slopes, RSS and fitted C also match results/t275.md (checks.csv).

## Loader

The logged values reproduce with the committed reader, which keeps letters inside {...}. So they
are judged under it. With those letters deleted, 77 of 80 pass, all calls unchanged:

| Failing row | Logged | Braces deleted | Where |
|---|---:|---:|---|
| MULTI D(3072) | 1.15 | 1.10 | results/t275.md:7 |
| two-scale C1 (about) | 126 | 100 | findings.csv:278 |
| two-scale C2 (about) | 3200 | 2500 | findings.csv:278 |

The two C rows are exact comparisons of grid values.

## Blind pass

Committed before any T275 code was read (blind.json). It guessed the word measure and did not
reproduce the curve: Voynich D ran 1.09 to 1.96 with braces deleted, and its call was "yes" with
braces kept. The controls could not be built from the row, so the blind pass left them out.

## Sources read before the counts

results/t275.md, the T275 row, the T274 row (T275's parent; T275 does not name the measure),
finding F277 and issue #1042. After the blind pass was pushed: T275's script and the scripts it
takes its conventions from. None was run or imported; t1439_recount.py rewrites the steps.

## Unstated steps

See unstated.csv. variants.json holds the measured alternatives (exploratory, chosen after
seeing results).

## Text slips

1. findings.csv:278 (F277) gives ONE as "1.03..1.20". Its D runs up to 1.22 (s = 1536) and ends
   at 1.14 (results/t275.md:6). Issue #1042 repeats the figure.
2. findings.csv:278 says Voynich differences "rise steadily". They fall from 1.60 to 1.58 at 3072
   and from 1.74 to 1.72 at 12288.
3. tasks.csv:276 says "24-word blocks". The code draws 24-word windows starting at any word
   (scripts/t275_scalefree.py:64).

## What ran

Python 3.14, standard library only, one process at nice 10, from the repository root. ZL is
ZL3b-n.txt, NAIBBE is naibbe_tables.csv from the research archive, BIBLES holds German.xml.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1439_blind.py ZL results/t1439/blind.json` | 0 |
| `python3.14 -I -B scripts/t1439_recount.py ZL NAIBBE BIBLES results/t1439` | 0 |
| `python3.14 -I -B scripts/t1439_checks.py ZL NAIBBE BIBLES results/t275.md results/t1439` | 0 |

The last two were run twice, the second time into <scratch>. `cmp` exit 0 for recount.json,
checks.csv and variants.json.
