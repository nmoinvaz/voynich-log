# T1288: independent recount of T807's slot counts

**Verdict: supported.** All 26 deciding values match exactly once the steps
T807's plan leaves open follow the reviewed code. No value comes from random
draws, so no Monte Carlo tolerance applies. The audit of 894 findings was not
checked.

One convention matters beyond wording. The reviewed code drops `<~>` with the
other markup and joins the words on both sides (`scripts/t807_branches.py:49`).
IVTFF 2.0 defines `<~>` as a drawing interruption, like `<->`, and lists both as
word separators. Read that way there are 39,026 word slots, not 39,020. The
touched count stays 809 and the share stays 2.07%. This sits on lines
f34r.4 to f34r.9 (`ZL3b-n.txt` lines 1416 to 1422).

The reader's word filter also matters. The frames keep words of a-z only, so
an opener that turns unreadable or takes a rare-glyph code drops out and the
next word stands in. Keeping every word gives 14 opening glyphs, not 30, and 23
paired glyphs, not 49.

## Blind pass

Committed and pushed before any T807 or T792 code or table was opened
(`scripts/t1288_recount.py`, `blind/`).

| Deciding value | T807 | Blind | Cause |
|---|---:|---:|---|
| Word slots | 39,020 | 39,026 | `<~>` read as a separator |
| Touched slots | 809 | 806 | recount bug, empty first choice |
| Touched label slots | 70 | 68 | same bug |
| Line-opening words | 103 of 4,023 | 104 of 4,035 | fRos, unreadable and rare-code words |
| Line-opening glyphs | 30 | 14 | same |
| Paired opening words | 166 of 3,311 | 168 of 3,321 | same, and `@` paragraph starts |
| Paired opening glyphs | 49 | 23 | same |
| Readable labels | 59 of 1,159 | 59 of 1,178 | readable taken as "no `?`" |
| T409 label closers | 13 of 1,072 | 13 of 1,082 | rare codes counted as eligible |

728 loci and 817 groups matched, but were seen before the plan was written (see
`plan.md`). `unstated.csv` gives the effect of each open step on its own.

## Runs

From the repository root, with `D=~/Source/voynich-log/dl/ivtff/ZL3b-n.txt`
(SHA-256 `bf5b6d4a...ccafc`, equal to `results/t783/sources.csv`):

```sh
nice -n 10 python3.14 -I -B scripts/t1288_recount.py $D results/t1288/blind
nice -n 10 python3.14 -I -B scripts/t1288_convention.py $D results/t783/pairs.csv results/t1288
```

Both exited 0. A second run of each was byte identical (`diff -r`, `cmp`).
`checks.csv` has 86 rows and no failure. `cases.csv` lists the affected keys.

## After the blind pass

The convention script was written after reading the reviewed code. It shares no
code with it. Its first run failed one non-deciding pair: third-choice positions
2 against 3. The recount had left out a position lost to an unreadable choice.
That was a recount bug and was fixed; no tolerance changed.

The non-deciding rows cover the other position counts, the A/B, T679, T294 and
T790 exposures, the gate counts and the T782 plant pairs. All match.

## Text slip

`results/t807/README.md:66` and F897 (`findings.csv:898`) call T679's 37 of 624
"later-line words". The 624 units are line pairs
(`scripts/t807_findings.py:163`, F763).
