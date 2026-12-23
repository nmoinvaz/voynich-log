# T1518: recount of T187

**Verdict: supported.** Every deciding value matches under the reviewed conventions, and
the call follows. Both B hands shorten line-final words by 5% or more, with the range above 0.

| Hand | Lines | Shortening | T187 range | Recount range (own seed) |
|---|---:|---:|---|---|
| 2 | 1,051 | +5.4% | +3.2 to +7.7 | +2.9 to +7.5 |
| 3 | 815 | +7.8% | +5.5 to +10.4 | +4.8 to +10.7 |

checks.csv has no failing row. The T169 Voynich B row, which decides nothing, matches too.

## Blind pass

blind.csv was pushed before any reviewed code was read. It gave +5.2% (+2.6 to +7.7) for
hand 2 and +6.8% (+4.4 to +9.5) for hand 3, with the same call. It did not match the line
counts (1,055 and 892). The gap comes from the unstated steps below, mostly the limit to
language B pages for hand 3.

Only the two top docstrings of the reviewed scripts were read before that push. Neither
states the rule.

## Unstated steps

unstated.csv lists them with their effect. toggles.csv switches one reviewed convention at a
time. Each hand's shortening stays at 5% or more under each switch. Ranges were not
computed for the switches.

- Only pages tagged `$L=B` count. This drops f58r, f58v (tagged A), f65r, f65v and f116v
  (untagged) from hand 3.
- A line needs 3 words.
- Words with anything but a to z are dropped before the first and last word are chosen.
- `<~>` joins the words on both sides.
- The "95% range" is the 6th and 195th of 200 sorted draws.

Letters inside braces are kept. T187 was logged after that reader change (results/t792), so
the committed loader is the logged one. toggles.csv gives the brace-deleting values.

## Caveat

Hand 2 sits close to the 5% line. In the 20,000-draw reference, 36% of resamples fall below
5% (hand 3: 2%). The rule is on the point value and on a lower end above 0, so the call
stands. It does not show that hand 2's true shortening is at least 5%.

## Runs

From the repository root, Python 3.14, standard library, one process at nice 10.

| Command | Exit |
|---|---:|
| `env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1518_blind.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` (twice, identical) | 0, 0 |
| `env PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1518_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt <scratch>/run1` | 0 |
| `env PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1518_recount.py ~/Source/voynich-log/dl/ivtff/ZL3b-n.txt <scratch>/run2` | 0 |

The two output folders are identical. No value depends on set order. The data file is
byte-identical to the copy the reviewed reader opens (SHA-256 starts bf5b6d4a).

## Departure from the plan

The range ends use the reviewed code's sorted draws 6 and 195, not interpolated percentiles.
Tolerances are as planned.

## Exploratory

replay_exploratory.csv reruns my script with the reviewed seed and draw order. All four range
ends come out as printed in T187.

## Text slips

None found in the T187 section of results/t184_192.md or in F189.
