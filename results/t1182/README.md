# T1182: does T777 reproduce on a replay of its own scripts?

**Supported.** T777's scripts, rerun unchanged, write the same four result files byte for byte. Every number in `results/t777/` and in F869 matches.

## Files

| File | `cmp` with `results/t777/` | Numbers compared |
|---|---|---|
| `gate_ZL3b.json` | identical | every gate value, ZL3b |
| `gate_IT2a.json` | identical | every gate value, IT2a |
| `t777.md` | identical | every table |
| `t777.svg` | identical | every plotted copy and the footnote |

## Hand-written numbers

`scripts/t1182_compare.py` recomputes these from the replayed gate files. Logged values are copied from the file named.

| Number | Logged in | Logged | Replayed |
|---|---|---|---|
| Largest predicted ending shift, points | README.md, F869 | .21 | 0.21 |
| Most copies told apart, of 20 | README.md, F869 | 1 | 1 |
| SE of s | F869 | 1.6 to 2.6 | 1.6 to 2.6 |
| Best reachable SE | README.md, F869 | 0.58 to 0.83 | 0.58 to 0.83 |
| SE the gate needs | README.md, F869 | about .29 | 0.29 |
| Times as many pairs needed | README.md | 4 to 8 | 4.0 to 8.1 |
| Filed statistic under forward only | README.md, plan.md | 0.54 to 0.82 (.5-.8) | 0.54 to 0.82 |
| Pairs with unseen body, ZL3b | README.md | 1,697 | 1,697 |
| ch fall in A and B, points | README.md | 7 | 7.2 to 7.4 |
| ch, later to first lines, % | F869 | 19 to 12 | ZL3b 18.9 to 11.8, IT2a 19.0 to 11.7 |
| p, later to first lines, % | F869 | .2 to 2 | ZL3b 0.2 to 2.1, IT2a 0.2 to 1.9 |
| Usable pairs | F869 | 3,000-4,000 | 3229 to 4203 |
| ZL3b first-line / later-line pairs | plan.md | 5,745 / 22,908 | 5,745 / 22,908 |
| IT2a first-line / later-line pairs | plan.md | 5,881 / 22,785 | 5,881 / 22,785 |
| ZL3b body 1+: pairs; SE; best SE; told | README.md, plan.md | 4,048; 2.56; 0.73-0.83; 1, 0 | 4,048; 2.56; 0.73-0.83; 1, 0 |
| ZL3b body 5+: pairs; SE; best SE; told | README.md, plan.md | 3,229; 1.98; 0.71-0.78; 1, 0 | 3,229; 1.98; 0.71-0.78; 1, 0 |
| IT2a body 1+: pairs; SE; best SE; told | README.md, plan.md | 4,203; 2.16; 0.61-0.68; 0, 0 | 4,203; 2.16; 0.61-0.68; 0, 0 |
| IT2a body 5+: pairs; SE; best SE; told | README.md, plan.md | 3,337; 1.59; 0.58-0.64; 0, 0 | 3,337; 1.59; 0.58-0.64; 0, 0 |

The `ch` fall of 7.2 to 7.4 points rounds to the logged 7. The pooled shares round to the logged 19 to 12 and .2 to 2.

## Other checks

- `t777_premise.py` has no committed output to compare. Its units, drop counts and filed statistic match the replayed gate, and its standard errors match to two decimals (`replay/premise.txt`).
- F869 says "rerun here: ZL gate identical". The gate files at e0fe04f3, committed with T777's plan, lack one field, `filed_forward`, that the final script adds. All 961 ZL3b and 876 IT2a values they share are unchanged.

## Commands

From the worktree root. The exit codes are in `replay/exit.txt`.

| Command | Exit |
|---|---|
| `scripts/t777_run.sh fixture results/t1182/replay` | 0 |
| `scripts/t777_run.sh gate results/t1182/replay` | 0 |
| `scripts/t777_run.sh report results/t1182/replay` | 0 |
| `nice -n 10 uv run -q --no-project --python python3.14 --with numpy python -I -B scripts/t777_premise.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible scripts ~/Source/voynich-log/dl` | 0 |
| `nice -n 10 uv run -q --no-project --python python3.14 python -I -B scripts/t1182_graph.py` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1182_compare.py` | 0 |

The only patched copy is `scripts/t1182_graph.py`, with its folder changed to `results/t1182/replay/`. The whole replay ran in seconds. No file exceeds 100 kB, so there is no `texts.sha256`.
