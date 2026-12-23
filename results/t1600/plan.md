# T1600 plan: do glyph choices drift along the inside of a line?

Issue #1203. Replication of Feaster (ICVM 2022, CEUR-WS Vol-3313 paper 12), read only through the
issue's summary. GC2a decides. ZL3b is exploratory. No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue's rule leaves open.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |
| `scripts/t442_ivtff.py` | `0a5eb9421bd669ee12d9cb62cb44f7a42d082ed7c920e8a4a1035da1651317e4` |

## Loader

- Lines: loci with locator `@` or `+` and a type starting `P`. `*P` and `=P` loci are out. `fRos` is in.
- Words: split at `.`, `,`, `<->` and `<~>`. `[a:b]` reads `a`. Braces, comments and apostrophes are
  removed.
- Choice: GC2a is read in EVA through T442's pooled v101 table, one v101 unit at a time.
- A word with `?` or `!` in the file's own text is dropped. In GC2a a word whose rendering holds `?`
  (an unmapped unit) is dropped too. `!` is a v101 sh shape, so the rule read literally drops it.
- Choice: a dropped word leaves the line before positions are counted. A line needs 4 kept words.
- Choice: glyphs are `cth ckh cph cfh ch sh`, one `@nnn;` code, or one character.

## Measures

- Rightwardness of a word: index / (words - 1). Mid-line: neither first nor last.
- Twin pairs, listed per file from mid-line type counts alone, each twin with 30 or more:

| Pair | A form | B form | Stated direction |
|---|---|---|---|
| ch | starts `ch` | the same with `sh` for `ch` | A further right |
| o | starts `o` | the same with `q` before it | A further right |
| t | holds `t` | one `t` read as `k`, `cth`/`ckh` included | A further right |

- Choice: a twin pair's difference is mean rightwardness of A minus B over mid-line tokens. The
  statistic D is the mean of those differences weighted by n(A) + n(B).
- Twin pairs in the stated direction: difference above 0. A tie does not count.
- Length control. Choice: pool the mid-line tokens of all listed A words and all listed B words, group by
  glyph count, take mean(A) - mean(B) in each count holding both, and weight by the count's tokens.
  For o/qo this compares o and qo words of equal length, which are not twins of each other.
- Null: 1,000 shuffles of mid-line words within each line, first and last words fixed,
  `random.Random(1600)` per file. The 99th percentile is the 990th smallest value. A pair exceeds it
  when D is strictly greater. One-sided p = (1 + shuffles at or above D) / 1001.

## Pass rule for one glyph pair

All three: D above the null's 99th percentile, the length-stratified difference above 0, and at least
2/3 of the twin pairs in the stated direction.

## Control, scored first

Run for each glyph pair with 5 or more GC2a twin pairs. Choice: each pair gets its own plant and gate.
The issue spells the plant out for `ch-` words only.

- Target: half of D in ZL3b for that pair, on ZL3b's own twin list. This is the one ZL3b value computed
  before GC2a is scored. A target of 0 or less cannot be planted, and the pair is control-failed.
- Shuffled copy: GC2a with mid-line words shuffled within each line.
- Plant. Choice: every mid-line word of the A family (all words starting `ch`, starting `o`, or holding
  `t`) moves with probability p. It swaps with a word drawn evenly from the mid-line places to its
  right that hold a word outside the family. Words are taken from right to left, so each moves once.
- p. Choice: bisection (20 steps) until the mean D over 200 shuffled copies equals the target, with the
  same random draws at every step. If p = 1 falls short, p = 1 is used and reported.
- 20 planted and 20 unplanted copies, each put through the whole pass rule. The copies are not the ones
  used to set p. Their seeds are strings starting `1600:`.
- Choice: the copies share the manuscript's null. A within-line shuffle and the plant keep each line's
  mid-line words, so the null is the same distribution for every copy.
- Gate: at least 18 of 20 planted pass and at most 1 of 20 unplanted pass. Otherwise the pair is
  control-failed and its GC2a values are not computed.

## Verdict

Per pair: `undecided` with fewer than 5 GC2a twin pairs, else `control-failed` if its gate fails, else
`passes` or `fails` by the pass rule.

Overall. The issue does not say how ungraded pairs combine; this is the choice:

| Pair outcomes | Verdict |
|---|---|
| all three pass | supported |
| all three fail | refuted |
| at least one passes and at least one fails | mixed |
| no fail, at least one ungraded | control-failed if any pair is control-failed, else undecided |
| no pass, at least one ungraded | control-failed if any pair is control-failed, else undecided |

## Reported, not deciding

- ZL3b: D, the length-stratified difference, twin pairs in direction and the null, for every glyph pair.
- Currier A and B (`$L`) and each hand (`$H`), in both files, with the whole file's twin list. A twin
  pair counts in a group only if both twins have a mid-line token there.
- Three other readings of the loader, in GC2a, for graded pairs, each with its own twin list:
  `*P` lines included; dropped words holding their places (the line needs 4 words counting them);
  `!` words kept as sh.

## Commands

Python 3.14, standard library, `nice -n 10`, one process.

```
python3.14 -B -s scripts/t1600.py check
python3.14 -B -s scripts/t1600.py pairs   <dl>
python3.14 -B -s scripts/t1600.py control <dl>
python3.14 -B -s scripts/t1600.py score   <dl>
```

The pair lists are committed before `control`, and the control before `score`. Each output is then
made again under `PYTHONHASHSEED` 0 to 4 and compared byte for byte.
