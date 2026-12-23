# T1360: recount of T167 (ligature words)

**Verdict: supported.** Under T167's conventions all 52 checks pass. Every count, share and
chi-square matches, the three p values are within tolerance, and the three calls follow.

The numbers depend on a filter that neither the report nor the task row states. T167 drops every
word that is not all `a-z` once the ligature braces are removed. That leaves out 102 ligature words
(60 with an apostrophe, 40 with an `@` code, 2 with both).

| Test | T167 | Recount | Recount p, 100,000 draws |
|---|---|---|---:|
| hand | chi-square 54, p .002 | chi-square 53.95, p .0020 | .0003 |
| section | chi-square 64, p .002 | chi-square 64.26, p .0020 | .00005 |
| line position | chi-square 10, p .014 | chi-square 9.96, p .024 | .0154 |

## With every word kept

This was the blind first pass, which also read `fRos` and left section A out.

| Line position | Share, T167's rule | Share, every word kept |
|---|---:|---:|
| first | 0.41% | 1.07% |
| mid | 0.80% | 1.05% |
| last | 1.00% | 1.17% |

- Hand and section stay clustered (p .002; chi-square 70.5 and 84.2).
- The line-position pattern goes away (chi-square 0.5, p .82). The low first-word share comes from
  the filter.
- The call "position is not significant at .01" holds both ways.
- "Hand 1 writes them twice as often as hands 2, 3 and 5" becomes 1.75% against .72% to .92%,
  which is 1.90 to 2.4 times.

## Unstated steps

Each was set back alone to the first-pass choice (`unstated.csv`).

| Step T167 takes | Failing rows | Effect |
|---|---:|---|
| drop words that are not all `a-z`, before positions | 37 | ligature words 271 to 373; position p .024 to .79 |
| skip `fRos` (locus pattern takes only `f<number><r\|v>`) | 10 | 37 more words, hand 4 and section C |
| remove `<~>`, joining the words around it | 6 | 6 more words |
| test sections A and Z too, though the table omits them | 2 | section chi-square 64.3 to 61.6 |

`Z` has no paragraph words, so the omitted group with words is A (279 words, no ligature).

## Text slips

| Where | Slip |
|---|---|
| `tasks.csv:168`, `findings.csv:170`, `results/t162_169.md:49` | none says that words with an apostrophe, `@` code or `?` are dropped |
| `results/t162_169.md:66` | section chi-square and p include A, which the table (floor of 300 words) does not list |
| `results/t162_169.md:70` | the position p is a within-page shuffle, labelled "permutation p" |
| `results/t162_169.md:72` | a raw Python dict is printed under the table |

## Independence

- The blind pass (`blind.json`, `blind.log`) was committed and pushed (9d7474ec) before
  `scripts/t162_169.py` was opened. No T167 log was opened.
- After it I read `t162_169.py`, `anomaly_map.headers` and the top of `t156_161.py`. I imported none.
- Exposure: in T1352 I read `t201_205.py`, `t156_161.py` and `vx.py`. None is T167's script. I do
  not remember T167's code from any earlier task.
- The blind pass missed, as the table above shows.

## Changes to the plan

- After the first run stopped with no counts printed: `$H=@` counts as hand `?`.
- The plan puts the report's full values on line 71. They are on line 72.
- `t1360_recount.py` gained an `if __name__ == "__main__"` guard after the blind commit, so the
  second script can load it. Its outputs are unchanged (cmp).

## Input

`~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`, sha256
`bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc`. T167 read a copy under
`voynich_20261028/data/`, which is not in the repository.

## Commands

From the repository root, with `D=~/Source/voynich-log/dl/ivtff/ZL3b-n.txt` and Python 3.14.10:

```sh
nice -n 10 python3.14 -I -B scripts/t1360_recount.py $D results/t1360/blind.json > results/t1360/blind.log
nice -n 10 python3.14 -I -B scripts/t1360_reviewed.py $D results/t162_169.md findings.csv results/t1360 > results/t1360/reviewed.log
```

| Run | Exit | Time |
|---|---:|---:|
| `t1360_recount.py`, twice, outputs identical by `cmp` | 0, 0 | 20 s |
| `t1360_reviewed.py`, twice, four outputs identical by `cmp` | 0, 0 | 25 s |

Two earlier runs exited 1 on a group with no words: the `$H=@` header in the first script, and
section Z in the second.
