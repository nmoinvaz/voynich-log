# T1004: replay of T583

**supported.** T583's committed script, rerun unchanged on its own seeds, reproduces every number in
`results/t583/` and in findings rows F678 and F679. `controls.md`, `t583.json` and `run.log` are byte-identical.
`t583.md` differs in one line, which names the output folder; its 206 other numbers are equal.

The whole of T583 was replayed, as set in `plan.md`. It took 50 s on the coordinator Mac.

## Commands

From the worktree root.

| Command | Exit |
|---|---:|
| `sh scripts/t1004_run.sh results/t1004/replay` | 0 |
| its step `t583_interior_y_origin.py`, through `scripts/t1004_one_worker.py` | 0 |
| `nice -n 10 python3 -P -s -B scripts/t1004_compare.py results/t1004/replay > results/t1004/compare.txt` | 0 |

Python 3.14.5, no third-party packages, `PYTHONHASHSEED=0`. The only departure is the pool cut from three
workers to one. No old script was changed or patched. `results/t583/` was not written.

The first run of the compare script reported one mismatch in F678's list of leading join spellings. The cause
was in that script: it ordered the spellings by all their interior y, so `oyr` (246, of which 2 from joins) came
before `eey` (220, all joins). Ordered by join count, the list is the logged one.

## Compared numbers

| Row | Number | Logged | Replayed | Match |
|---|---|---|---|---|
| F678 | join share of interior y, % | 51.5 | 51.5 | yes |
| F678 | seam share, % | 17.0 | 17.0 | yes |
| F678 | leading join spellings | y dy ey edy eey | y dy ey edy eey | yes |
| F678 | interior y per text, with joins | 1579 | 1579 | yes |
| F678 | Voynich B interior y | 227 | 227 | yes |
| F678 | ratio to Voynich B | 7.0 | 7.0 | yes |
| F678 | per text without joins | 766 | 766 | yes |
| F678 | ratio without joins | 3.4 | 3.4 | yes |
| F678 | per seed, lowest | 1410 | 1410 | yes |
| F678 | per seed, highest | 1886 | 1886 | yes |
| F678 | words per text | 22996 | 22996 | yes |
| F679 | T535 B y-words opening a line, lowest % | 4.7 | 4.7 | yes |
| F679 | T535 B y-words opening a line, highest % | 6.2 | 6.2 | yes |
| F679 | T535 B all words opening a line, % | 11.3 | 11.3 | yes |
| F679 | Voynich B y-words | 972 | 972 | yes |
| F679 | Voynich B y-words open | 355 | 355 | yes |
| F679 | Voynich B y share, % | 36.5 | 36.5 | yes |
| F679 | Voynich B all words, % | 10.7 | 10.7 | yes |
| F679 | Voynich B y over all | 3.4 | 3.4 | yes |
| F679 | Voynich A y-words | 704 | 704 | yes |
| F679 | Voynich A y-words open | 231 | 231 | yes |
| F679 | Voynich A y share, % | 32.8 | 32.8 | yes |
| F679 | Voynich A all words, % | 13.9 | 13.9 | yes |
| F679 | Voynich B y share, length 2+, % | 37.7 | 37.7 | yes |
| F679 | Voynich A y share, length 2+, % | 35.6 | 35.6 | yes |

Controls: for each of seeds 610-614 the regenerated lines and layout are byte-identical to
`results/t535/B_seed61N.*`, the units tile the words, and the origins sum to the stored interior-y total.

## Wording that does not quite fit the data

This changes no number and no verdict.

- F678 calls the leading spellings suffixes (y, dy, ey, edy, eey). That holds among join origins only. The
  spelling with the most interior y overall is the prefix `rych` (868, 11.0% of 7,895), whose y lies inside
  the entry (`results/t583/t583.md`, top-ten table).
