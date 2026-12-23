# T1586: recount of T140 (Psalm verses as lines)

**Verdict: supported.** All 24 deciding rows of checks.csv pass, the three gates come out as logged,
and the call is undecided, as in F138.

| Text | Value | T140 | Recount | Tolerance |
|---|---|---:|---:|---:|
| Latin | verses | 2510 | 2510 | exact |
| Latin | first / last info, % | 0.7 / 0.6 | 0.685 / 0.567 | last digit |
| Latin | kept, % | 22 | 15.6 | 65 |
| Latin | cuts kept, % | 164 | 127.8 | 148 |
| Hebrew | verses | 2460 | 2460 | exact |
| Hebrew | first / last info, % | 0.6 / 0.6 | 0.554 / 0.643 | last digit |
| Hebrew | kept, % | 17 | 27.8 | 73 |
| Hebrew | cuts kept, % | 71 | 50.2 | 1956 |

## The kept shares are very noisy

The four kept rows pass, but their tolerances are so wide that they could hardly fail. T140 takes
one random within-line sample and 5 shuffles. Over 1000 such draws (exploratory):

| Text | Logged, % | Mean, % | 95% of draws, % | Draws over the 30% bar |
|---|---:|---:|---:|---:|
| Latin | 22 | 26.5 | 10 to 52 | 32% |
| Hebrew | 17 | 26.4 | 7 to 59 | 30% |
| Latin cuts | 164 | 122 | 84 to 188 | 100% |
| Hebrew cuts | 71 | 92 | 40 to 192 | 100% |

With the reviewed code's own seeds the recount gives 21.93, 16.97, 163.62 and 71.26%, which round to
the four logged values (exploratory, added after the first adopted results).

The call does not depend on the draw. Last info is 0.57% and 0.64%, computed without draws, so the
song-like rule cannot be met. "Not song-like" needs both kept shares at 60% or more, which 1.1% and
2.4% of draws reach singly. The logged "17-22% kept" is one draw; the mean is about 26%.

## Blind pass

blind.json was pushed before any reviewed code was read. It used my own measures where the report
gives none. Verses match. The infos do not (Latin 3.4 / 3.2%, Hebrew 1.7 / 2.4%) because the measure
differs. Kept shares were 27% (Latin) and 26% (Hebrew), cuts 114% and 65%. Those infos would have
passed the 1.0% bar and made the call song-like, so the call depends on T104's definition of
line-position information, which the T140 report does not state.

## Hebrew source

T140 reads `dl/bible/Hebrew.xml`, not the OSHB text. OSHB (not judged) gives 2527 verses,
first / last info 0.56 / 0.64%, kept 17% on one draw (mean 22%).

## Unstated steps

See unstated.csv. The tables above use the reviewed code's convention.

## What ran

Python 3.14, standard library, one process at nice 10, `PYTHONHASHSEED=0`. No value depends on set
order, so no other hash seeds were run. Each script runs its pass twice and compares the outputs.

| Command | Exit | Output |
|---|---:|---|
| `sh scripts/t1586_blind.sh <scratch>` | 0 | blind.json |
| `sh scripts/t1586_adopted.sh <scratch>` | 0 | adopted.json, checks.csv |

## Text slips

None found in T140's report section, task row or F138.
