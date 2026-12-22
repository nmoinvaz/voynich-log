# T791 · Does the sh plume's shape carry the q-next link in Claston's alphabet?

**Refuted.** After `sh` the next word starts with `q` more often than after `ch` in Claston's v101 reading too (+10.5 points). The six shapes v101 gives `sh` do not differ in this: p = .295 within page and ending, .277 within word, .114 within line.

![q after each sh shape, against ch](t791.svg)

[Every table](t791.md) · [Plan](plan.md)

## Result

| Shape (v101) | Words | q next, against ch (points) |
|---|---:|---:|
| `2` | 2,956 | +9.9 |
| `3` | 459 | +13.4 |
| `5` | 349 | +13.5 |
| `%`, `+`, `!` pooled | 237 | +6.9 |

| Stratification | Holds | Informative words | p |
|---|---|---:|---:|
| A | page and the word's last two letters | 2,439 | .295 |
| B | section, language and word | 2,389 | .277 |
| C | line | 1,378 | .114 |

The verdict rests on B. The control, `sh` against `ch`, gave p = .0001, the smallest that 10,000 shuffles can give.

## Gate

Passed on stand-in shapes and `q`, and committed before the real score. 200 runs per arm.

| Plant | Counted | Bar | Called |
|---|---|---|---:|
| shapes `3`, `5`, rare +8 points | A and B | >= 150 | 171 |
| none | A and B | <= 20 | 4 |
| word, page, line clustering, independent | A and B | <= 20 | 5, 3, 3 |
| word, page, line clustering, tied | A, B and C | <= 20 | 7, 2, 7 |

B alone found the +8 plant in 184 runs, and all three tests in 127.

## Departure from the filed rule

Amended before scoring. The first gate (commit `44d2c835`) drew shape and `q` clustering independently. A line plant that ties the two is called by A and B in 200 of 200 runs. The amended rule adds C, and asks A, B and C for "supported". "Refuted" is unchanged.

## Limits

- The refutation covers a difference of about 8 points between shape `2` and the other three classes together. One of them differing alone by that much could be missed: a check before filing found +8 on shape `3` alone in 49% to 64% of runs.
- Only v101 records the shapes, so there is no second transcription.
- A shape that Claston read unreliably would dilute a real difference.
- The gaps against `ch` by shape are descriptive. No test was run on them one by one.
- The gate simulates `q` at the real share of each section, language and word cell.

## Reproduction

From the worktree root:

```sh
scripts/t791_run.sh fixture
scripts/t791_run.sh gate
scripts/t791_run.sh score
scripts/t791_run.sh report
uv run --python python3.14 python scripts/t791_graph.py
```

A second run of `gate` and of `score` wrote the same files. `scripts/t791_linec.py` made the counts in `linec.txt` that led to the amendment.
