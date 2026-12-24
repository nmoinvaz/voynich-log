# T1789: do the codebook models reproduce the merge signature? (#1395)

**Undecided.** None of the nine models matches both sections: T213 matches B only and T467 matches A only. Timm's text, which has no plaintext, also falls inside band B.

![G against word types removed, with the two bands](t1789.svg)

## Gate

The gate passed before any model, Timm or Naibbe text was scored.

| Control | Value | Bar | Result |
|---|---|---|---|
| Reproduction of T1774 | 18 of 18 texts and check values equal | 18 of 18 | pass |
| German forecast table | equal | line for line | pass |
| Planted German, 3 spellings, median | G 2.067, removed 54.2% | inside band A | pass |
| Raw German, median | G 0.661, removed 26.6% | inside neither band | pass |

## Deciding values

Band A: G 1.4445 to 2.4075, removed 53.2% to 73.2%. Band B: G 1.23075 to 2.05125, removed 50.0% to 70.0%. ✗ marks a value outside its band. Models are medians of generator seeds 1 to 5. Timm is one text, scored whole, with the median of shuffle seeds 1776 to 1780.

| Text | A: G | A: removed | A | B: G | B: removed | B |
|---|---:|---:|---|---:|---:|---|
| T213 | 1.538 | 52.3% ✗ | no | 1.633 | 51.1% | **yes** |
| T333 | 3.875 ✗ | 80.5% ✗ | no | 0.819 ✗ | 76.3% ✗ | no |
| T335 | 0.506 ✗ | 63.2% | no | 1.188 ✗ | 62.0% | no |
| T466 | 1.044 ✗ | 76.3% ✗ | no | 1.079 ✗ | 76.2% ✗ | no |
| T467 | 1.855 | 72.1% | **yes** | 2.077 ✗ | 70.1% ✗ | no |
| T486 | 2.100 | 75.4% ✗ | no | 2.655 ✗ | 73.3% ✗ | no |
| T530 | 0.995 ✗ | 58.7% | no | 0.991 ✗ | 52.1% | no |
| T544 | 1.121 ✗ | 45.9% ✗ | no | 1.061 ✗ | 45.2% ✗ | no |
| T546 | 0.857 ✗ | 45.3% ✗ | no | 0.848 ✗ | 45.0% ✗ | no |
| Timm | 1.335 ✗ | 64.7% | no | 1.335 | 64.7% | **yes** |

| Rule | Needs | Found | Met |
|---|---|---|---|
| supported | a model matching A and B, and Timm matching neither | no model matches both; Timm matches B | no |
| refuted | no model matching either section | T213 B and T467 A match | no |

No model section was left unrun, the input hashes matched, and the two runs are identical.

The near misses do not carry the verdict. T467 B is outside by .026 on G and 0.1 points on types removed. T213 A is 0.9 points short on types removed. With either inside, Timm's match on B would still block "supported".

## Beside

- T213 B and T467 A match at all 5 generator seeds. T335 B matches at 2 and T467 B at 1.
- The verdict is undecided at each of shuffle seeds 1776 to 1780. At 1779, T335 B also matches.
- No model section is inside all three of T1787's word-statistic bands. T467 A has a link before the merge of .332 against IT2a's .082. T213 B has 4,227 types against 2,593.
- ZL3b is inside both bands: A G 1.699, removed 62.9%; B G 1.493, removed 59.0%.
- Naibbe is in neither: G 0.179, removed 75.0%.

[score.md](score.md) has the seed ranges and the types, one-off share and link of every text.

## Commands

| Command, from the repository root | At | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1789_gate.py <scratch>` | 5331ac84 | 1 |
| `python3.14 -B -s scripts/t1789_gate.py <scratch>` | cbfac95e | 0 |
| `scripts/t1789_run.sh <scratch>` (hash seeds 0 and 4, then `cmp`) | cbfac95e | 0, 0, 0 |
| `python3.14 -B -s scripts/t1789_graph.py` | 83fbca81 | 0 |

The solver is not called or built. Its last commit at this checkout is 73d38a1c.

## Departures

- The first gate run failed on a parser bug. The forecast check read `explore.md` from the first line starting "German ", which is a line of prose above the table. The 13 printed lines did equal the table. The run stopped there, with the failed gate and the unrun score scripts committed as 9d245c76. With the coordinator's approval, only the parser was fixed: it now reads the table under its own heading. The gate was rerun and committed as cbfac95e. No bar changed, and no model, Timm or Naibbe value had been computed.
- The score also reports the median link after the merge. It was added after the plan commit and before any model value, and it decides nothing.

Nothing in the plan's rule or bars was found wrong.

## Limits

- G is a ratio. Where the link before the merge is near zero it swings widely: T333 A runs from 1.28 to 7.32 on links of .0065 to .013.
- The plant shows only that band A can be met.
- Timm is one output file.

## Files

- [plan.md](plan.md), [gate.md](gate.md), [score.md](score.md), with `gate.json` and `score.json`.
- `scripts/t1789_*`. `scripts/data_graphs.py` is used unchanged.
- Model texts are not committed. Their sha256 are in `gate.json` and `score.json`.
