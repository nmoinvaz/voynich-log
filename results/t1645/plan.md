# T1645 plan: independent recount of T1607

Issue #1248. A recount of T1607 (#1210), written and pushed before any count. No decoding: positions of
words are measured.

## What has been read

- `results/t1607/README.md` and `plan.md` (branch `runs/i1210-t1607`), `results/t1600/README.md` and
  `plan.md` (branch `runs/i1203-t1600`), the T1600 and T1607 task rows and issue #1248. So every target
  value is known before the recount.
- The v101 table `results/t442/t442b_tables.json` (data) and the T442b map report `t442b_map.md`. The
  table under key `GC` is taken as the pooled one: it maps 54 units, the count the report gives for
  pooled.
- The transliteration files: locus codes, markup and character counts.
- One-line notes from earlier sessions on this machine were loaded at session start. They say that drift
  was supported in GC2a. The notes themselves were not opened.
- No T1607, T1600 or T442 script, log or import has been opened, imported or run. No step below comes
  from memory of their code.
- The same runner has rendered GC2a in earlier tasks (T1606, T1632). Those scripts are not opened or
  imported here.

## Inputs

| File | SHA-256 |
|---|---|
| `dl/ivtff/GC2a-n.txt` | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `dl/ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `results/t442/t442b_tables.json` | `688e8b0a90b685a3cf8fcdd086b96de4847e9b897b7415c5ac370e8f253bc45f` |

The script stops if a hash differs.

## Parse steps

1. Read each file line by line. A page header (`<f1r> <! ...>`) sets `$L` (Currier) and `$H` (hand).
2. Lines kept: loci with locator `@` or `+` and a type starting `P`. `*P` and `=P` are out.
3. Text: delete `<!...>` comments. Turn `<->` and `<~>` into word breaks. Delete every other `<...>`
   tag. `[a:b]` reads `a`. Delete the characters `{`, `}` and `'`, keeping what braces held. Split at
   `.`, `,` and spaces. Empty pieces are dropped.
4. GC2a: a word whose file text holds `?` or `!` is dropped. Each unit (one `@nnn;` code or one
   character) is rendered through the table. A unit not in the table renders `?`. A word whose rendering
   holds `?` is dropped. ZL3b: a word holding `?` or `!` is dropped.
5. A dropped word leaves the line before positions are counted. A line needs 4 kept words.
6. Glyphs, on the rendered string from the left: `cth ckh cph cfh ch sh`, one `@nnn;` code, or one
   character.
7. Rightwardness is index / (words - 1). Mid-line words are all but the first and last.

## Measures

- Twin pairs, from mid-line type counts alone, both twins with 30 or more:
  ch: A starts `ch`, B is A with `sh` for that `ch`. o: A starts `o`, B is `q` + A. t: A holds `t`, B
  is A with one `t` read as `k`, one pair for each such B.
- Pair difference: mean rightwardness of A minus B over mid-line tokens. D: mean of the differences
  weighted by n(A) + n(B).
- Twins ahead: pairs with difference above 0. Bar: at least 2/3 of pairs.
- A and B columns: mean rightwardness over the mid-line tokens of the distinct listed A words, and of
  the distinct listed B words.
- Length-stratified: those same tokens grouped by glyph count; mean(A) - mean(B) in each count holding
  both, weighted by the count's A and B tokens.
- Null: one `random.Random(1600)` per file. 1,000 times, shuffle each line's mid-line words, lines in
  file order. All three pairs are read from the same shuffles. q99 is the 990th smallest D.
  p = (1 + shuffles with D at or above the observed D) / 1001.
- Pass, per pair: D above q99, length-stratified above 0, twins ahead at least 2/3.

## Plant and control

- Target: the full-precision ZL3b D of this recount.
- Copy: GC2a with mid-line words shuffled within each line.
- Plant: in each line, mid-line places from right to left. A word of the A family (starts `ch`; starts
  `o`; holds `t`) moves with probability p: it swaps with a word drawn evenly from the mid-line places
  to its right holding a word outside the family. With no such place it stays.
- p: 20 bisection steps on [0, 1] so that the mean D of 200 copies equals the target; the midpoint of
  the last interval. Each copy is seeded `1600:cal:<pair>:<i>` at every step. p = 1 if it falls short.
- Gate copies: 20 planted, seeded `1600:plant:<pair>:<i>`, and 20 unplanted, seeded
  `1600:null:<pair>:<i>`. Each is judged by the whole pass rule against the manuscript's q99.
- Gate: at least 18 planted pass and at most 1 unplanted.

## Reported values that do not decide

- Currier A and B and each hand, with the file's twin list; a pair counts in a group only if both twins
  have a mid-line token there. The group's q99 comes from the file's 1,000 shuffles, restricted to the
  group's lines.
- Three other readings of the loader, each with its own twin list and null: `*P` lines included; dropped
  words holding their places (the line needs 4 words counting them; they are shuffled with the rest and
  enter no list); `!` words kept (their units rendered as the table has them).

## Tolerances

`h` is half the last printed digit. `SE_t` and `SE_o` are the target's and the recount's standard errors.
Where the target's draw count is not yet read, `SE_t = SE_o`.

| Value | Rule |
|---|---|
| Twin pair counts, twins ahead, twin bars, A, B, D, length-stratified, ZL3b D, plant targets | exact to the printed digits |
| q99 | within 4 sqrt(SE_t^2 + SE_o^2) + h; SE_o = (x(993) - x(987)) / 2 of the own sorted null |
| 1.5 x q99; target - q99; target / q99 | the q99 tolerance carried through, + h |
| p | share of 1,000; pooled SE where at 0, 1 or the floor, as below; + h |
| Mean planted D, and its offset from target | SE_o = sd of the own planted D / sqrt(20); same rule + h |
| Planted and unplanted pass counts | shares of 20: 4 sqrt(SE_t^2 + SE_o^2) + 0.5 / 20 |
| A share at 0 or 1, or p at the floor, in either run | both SE = sqrt(pbar (1 - pbar) / n), pbar = (hits_t + hits_o + 1) / (n_t + n_o + 2) |
| Pass, fail and gate outcomes of non-deciding rows | same outcome, or the own margin is within the q99 tolerance |

No value here depends on set order: every set is iterated sorted. `-I` ignores `PYTHONHASHSEED`, so the
two repeat runs use random hash seeds and must be byte-identical.

## Verdict

Deciding rows, for each of ch/sh, o/qo and t/k: the plant target, q99, planted pass count, unplanted pass
count, gate outcome, A, B, D, p, length-stratified difference, twin pairs and twins ahead, pass outcome;
and the overall call (all three pass: supported; all fail: refuted; one of each: mixed).

- supported: every deciding value matches and the gates and the call follow.
- refuted: a deciding value fails, with the concrete case.
- undecided: a deciding check cannot run.

A gate that a one-draw difference flips is judged by the count's tolerance, not as exact.

Unstated steps: after the counts below are pushed, T1607's code is read. Each step this plan left open
and the code took differently goes in `unstated.csv`. The verdict is judged under the code's convention,
with this plan's counts reported beside it.

## Commands

```
nice -n 10 python3.14 -I -B scripts/t1645.py ~/Source/voynich-log/dl <out>
```
