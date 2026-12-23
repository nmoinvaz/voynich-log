# T1539 · Recount of T641

**Refuted, on two values in F721's text.** T641's result itself reproduces: the same five
manuscripts fail the gate, so no opening share was to be scored.

| F721 (`findings.csv:722`) | Logged | Recount |
|---|---|---|
| Fewest later lines among the five | 406 | 398 (L1) |
| Largest best reachable z among the five | 4.92 | 4.91 (L3, 4.914716...) |

Neither is in `results/t641/`. `t641.md` gives L1 398 later lines and L3 4.915, both right.
406 is the fewest among the other four (L5). 4.92 looks like 4.915 rounded a second time.
The correct text is "4.47-4.91" and "398-443 later lines". The T1539 task row and #1142 repeat
both values. The plan noted the 398 before any count.

## Results

[checks.csv](checks.csv): 402 checks, 400 pass, under the reviewed code's conventions.

| Check | T641 | Recount |
|---|---:|---:|
| Manuscripts, Latin | 12, 8 | 12, 8 |
| Physical lines | 13,692 | 13,692 |
| Marked, Joined, Rare | 345, 1,190, 2,580 | 345, 1,190, 2,580 |
| Later lines set aside | 30.9% | 30.9% |
| Manuscripts without a feasible shortage | L1, L3, L5, L6, L7 | the same |
| Shuffles flagged | 0 of 240 | 0 of 240 |
| Plants found in the other seven | 20 of 20 each | 20 of 20 each |
| T632 ZL and IT2a opening rows | 36 | all 36 match |

The draw-based values are flags and plant finds, at 20 draws per manuscript. None differs.
No value depends on set or dict order, so hash seeds were not varied.

## Blind pass

[blind.json](blind.json) was pushed before any T641 or T632 code was read (commit 597bf5d5).
It gave the same gate outcomes, but 61 checks failed: the two above and 59 from two unstated
steps.

## Unstated steps

[unstated.csv](unstated.csv) drops one convention at a time. Two matter.

| Step | Code | Plan | Checks that fail without it |
|---|---|---|---:|
| Terminal punctuation | any Unicode punctuation (`t641_ordinary.py:60`) | `. ; : ! ? ·` | 30 |
| `fRos` in T632's ZL rows | dropped (`nulls_hapax_confirm.py:20`) | kept | 29 |

The first rule also counts the Tironian `⁊`, which is the word "and", as terminal punctuation.
The narrower rule changes no gate.

Five more steps change no cell: `¬` as a split mark, the pilcrow set, case folding order,
`Random.sample` for the shuffle, and a paragraph mark on a line with no readable word.

Both passes read these the same way, so they were not toggled: a block is in a main zone if it
is untagged or its label starts `MainZone`; the predecessor is the previous counted line of the
block; at most one token is removed per line; the vocabulary uses every counted line. The `<~>`
join and the a-z word rule were known from the ledger.

## Not checked

The split fixture, the synthetic shuffles and plants, the mutation table and the coordinator's
"rerun here: output identical". The plan set these as not deciding.

## Exposure

- A ledger search before the plan showed rows from later tasks about T641 and T632. The plan
  lists what they revealed.
- This runner's memory notes said an inherited reader drops `fRos`. The blind pass kept it.
- T641 imports, directly or indirectly, `vx.py`, `t045_separators.py`, `t062_burst.py`,
  `t156_161.py`, `t177_183.py` and `t252_joins.py`, which this runner read in earlier tasks.
  None was opened in this task before the blind push. The recount imports none of them.
- The recounter wrote neither T641 nor T632 and remembers no T641 code.

## Commands

Run on macOS with Python 3.14 (the issue names surface-laptop-4 and 3.10; the coordinator
assigned this Mac). The sources are in `~/Source/voynich-log/dl`, and all 162 hashes match.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1539_recount.py ~/Source/voynich-log/dl results/t1539` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1539_checks.py results/t1539 > results/t1539/checks.txt` | 0 |
| both again into `<scratch>`, then `cmp` of all six outputs | 0 |
