# T1652 plan: is the sh-then-q link made by a shared place on the line?

Issue #1255. A new test, not a recount. No decoding: word counts and positions are measured.

Written and pushed before any gap is computed. "Choice" marks a step the issue leaves open.

## What has been seen

- Logged earlier: T619 (F689, gap about 11 points in ZL3b and IT2a over plume slots), T791 (GC2a) and
  T1607 (drift). T619 did not use this test's tokens or strata.
- This task: mid-line type counts ([twins.md](twins.md), pushed first), token counts per twin x stratum,
  and the q count of each pooled over sh and ch ([forecast.md](forecast.md)). No count of q after sh or
  after ch alone has been made, so no gap is known.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/IT2a-n.txt` (deciding) | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` (exploratory) | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |
| `scripts/t442_load.py` | `06c277702f5124df3a2ec4c79929b0aeae6c3889ed84715f79c3413f2364e339` |
| `scripts/t1600.py` | `d1d3a19c6fe7035771b65d3b8bbb633294d9d3efa9d158c504648839943e2237` |

## Tokens

- Choice: T1607's deciding loader, `t1600.load`: `@P` and `+P` lines, words with `?` or `!` dropped,
  lines with 4 or more kept words. A dropped word leaves no place, so the next word is the next kept one.
- Twins: T1607's ch/sh pairs, both forms 30 or more mid-line tokens. 18 pairs in IT2a, 19 in GC2a.
- Choice: every twin token with a next word on its line counts, the first word of a line included.
  T1607 uses mid-line words to choose types; the issue asks here only for a following word.
- Rightwardness of word i of n (from 0) is i/(n-1). Bin: min(4, floor(5i/(n-1))). The next word's bin is
  that of word i+1.
- Next word starts with q: its first letter is `q`.

## Statistic

- Stratum: (sh/ch word's bin, next word's bin). A stratum counts if it has both forms.
- Stratified gap: share of q after sh minus share after ch in each stratum, averaged with the stratum's
  token count (both forms) as weight. Twins are pooled inside a stratum.
- Unstratified gap: the same two shares over all tokens in the strata that count.
- Share: stratified over unstratified.

## Null

10,000 permutations of the sh/ch label within twin x stratum, `random.Random(1652)`. Choice: the q count
among sh labels in each twin x stratum is drawn from its exact hypergeometric law, which is the law a
shuffle of the labels gives it. Choice: p is one-sided, (1 + null gaps at or above the observed) / 10,001.
The null holds the link between twin types, so its mean need not be 0. It is reported.

## Positive control (scored first)

20 copies, seed `1652:planted:k`. Labels are permuted within twin x stratum. Then, for each word now
labeled sh, the next word is set to start with q with probability .08. Words labeled ch are untouched.

Choice: "with probability .08 more than after ch" is read as the chance of setting q. The other reading,
a q share .08 higher after sh, plants a larger link. Under this one the expected gap is .08 x (1 - share
of q already there), about 5.4 points.

A copy passes if its stratified gap has p below .01 under its own null. Fewer than 18 of 20 passing is
`control-failed`, and no manuscript gap is computed. Each reading has its own control. The deciding one
is IT2a's. A failed GC2a control only withholds GC2a.

## Power forecast (before any gap)

Normal approximation from the twin x stratum counts, [forecast.md](forecast.md). The share of copies
expected to pass:

| Reading | Planted gap | Gap needed for p below .01 | Expected share passing (bar .95) |
|---|---:|---:|---:|
| IT2a | 5.36 points | 3.01 points | .963 |
| GC2a | 5.42 points | 2.88 points | .978 |

IT2a is above 95%, so the control runs.

## Verdict (IT2a)

| Condition | Verdict |
|---|---|
| fewer than 18 of 20 planted copies pass | control-failed |
| p above .05, or stratified gap under 1/4 of unstratified | refuted (made by position) |
| p below .01 and stratified gap at least 1/2 of unstratified | supported (a word-pair habit) |
| otherwise | mixed |

Choice: if the unstratified gap is 0 or less, the share is not defined; the verdict is then refuted when p
is above .05 and mixed otherwise.

## Reported, not deciding

- The gap in each of the 25 strata, and by each word's bin alone.
- Currier A and B: the same statistic and null on that language's tokens.
- GC2a, all of the above.

## Commands

Python 3.14, standard library, one process, `nice -n 10`.

```
python3.14 -I -B scripts/t1652_twins.py <dl>
python3.14 -I -B scripts/t1652_lib.py
python3.14 -I -B scripts/t1652_forecast.py <dl>
python3.14 -I -B scripts/t1652_control.py <dl>
python3.14 -I -B scripts/t1652_score.py <dl>
```
