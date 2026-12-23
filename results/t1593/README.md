# T1593: recount of T450 (Lull's combinatory alphabet)

## Verdict: supported

All 61 deciding rows of `checks.csv` pass. The controls and the call follow: table reproduction
passes, harness reproduction fails at 1e-9 on drift only, the call is `control-failed` as written and
`refuted` with the drift tolerance relaxed to 1e-3.

Traits missed of 12, recounted and equal to T450 in all 16 cells:

| Layout | Timm | Bible | Pliny | TableSeq | TableCol | TableRand | FigRot | FigRand |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 7 | 9 | 9 | 11 | 11 | 10 | 9 | 10 |
| B | 4 | 8 | 10 | 10 | 10 | 9 | 10 | 10 |

## Points to weigh

1. F546 says "types 816 or 84 per 10k". TableRand has 814. I classed this sentence as supporting when
   I wrote the checks, after I had seen the value. Read strictly, so that every variant must give 816
   or 84, it is a failing case and the verdict would be refuted.
2. The relaxed call is narrow: FigRot only ties plain Latin on A (9 against 9).
   - The tie needs T450's amendment that counts an undefined halves trait as a miss. T450's plan,
     amendment and results entered the repository in one commit (ad5b7131), so history cannot show
     that the amendment came before scoring.
   - It also needs the scorecard's edge MI definition. With my blind definition, swapped in alone, the
     call turns undecided (`effects.tsv`, `edge`).
3. TableRand's 10 and 9 include a reset match. Reset on a random text is a ratio of two near-zero
   excesses. Three other stream or layout choices turn that match into a miss.
4. "Word-pair MI and near-repeats are many times too high" holds for TableSeq, TableCol and FigRot
   (7 times the Voynich value or more). TableRand and FigRand have no excess. I set the "over 3 times"
   bar when I wrote the checks.
5. The "about 3e-5" drift gap passes only through the plan's widening of the seed range. T450's largest
   gap is 3.44e-5. The largest gap per seed, seeds 0 to 4, runs from 6.35e-5 to 1.21e-4.
6. Possible defect in shared code: `ranks()` at `scripts/t177_183.py:125` gives tied values ranks by
   position, not their average. Averaging moves rho by up to .010. It changes no drift flag, miss count
   or gate. I followed the reviewed convention and did not change the file.

## Failing supporting rows and text slips

| Where | Says | Recount |
|---|---|---|
| results/t450/REPORT.md:38 | near-repeat +273% to +655% | +218% to +655%: FigRot is +227% and +218% (t450.md:22, :40) |
| results/t450/REPORT.md:36, findings.csv:547 | types 816 or 84 | TableRand 814 (t450.md:26, :44) |
| results/t450/REPORT.md:24, scripts/t450_lull.py:127 | drift rho moves about 1e-5 with the seed | up to 1.7e-4 on the three gated texts, seeds 0 to 4 |
| findings.csv:547 (F1230 sentence) | drift gap up to 7.1e-5 | 1.21e-4 within seeds 0 to 4: 7.1e-5 is one run's figure, not a bound |
| results/t450/REPORT.md:37 | figure variants hit the end-lock band (.68) | FigRand B is .686, which rounds to .69 |
| results/t450/REPORT.md:42 | counting undefined halves as a miss does not change the verdict | true if halves is dropped for every text; false if it is only not counted for the figure variants (A FigRot 8, plain Latin 9: undecided) |
| results/t450/res_B.json:45 | Pliny B drift rho .233484 | not a slip: 6e-6 outside the widened range of seeds 0 to 4 |

REPORT.md:24 also says the gap is "about 3e-5 in 6 cells". The six gaps run from 7e-7 to 3.4e-5.

## What was blind and what was not

- Counted before reading any T450 code (commit cc7cabf5): the table facts, and types, one-edit share,
  word-length CV, end lock, edge MI and last-sign share under my own definitions (`blind.tsv`). The
  blind Voynich token counts (A 10778, B 22908) differ from the reviewed ones (11194, 22996).
- The other traits, the competitor rows and the decision were rebuilt after reading the code, in my own
  script. Agreement there shows that the stated code conventions reproduce the values. It does not
  test whether those conventions are the right ones.
- `unstated.csv` lists 19 steps the reports leave open, each with its effect. The seven with a runnable
  alternative are swapped in one at a time in `effects.tsv`.
- The committed loaders are the ones T450 ran: they have not changed since before its results commit.

Read before the blind counts were pushed: results/t450/, F546 (the same search also printed F544 and
F545), task rows T177, T183, T209, T448 and T450, results/t448/t448.md, the first 600 bytes of
t448.json and results/t209_scorecard.md. A memory index line mentioned an earlier replay of T450
(T1137). No closed script was opened and no header printed.

Read after the recount had run, before it was committed: results/t1137/seeds.md, three lines of its README
and one of quoted.md, to check the F1230 sentence. No tolerance or convention changed because of it.

Earlier exposure: notes from this runner's earlier tasks name vx.py, mx.py, scorecard.py,
anomaly_map.py, slot_types.py, song_check.py, t130_133.py, t156_161.py and t177_183.py, which T450
imports directly or through another file. None of their text was available when the blind counts were
made.

## Commands

Run from the worktree root with Python 3.14.10, standard library only, one process at `nice -n 10`.
Data is read from ~/Source/voynich-log/dl. No solver is used.

| Command | Exit |
|---|---:|
| `gsha256sum -c SHA256SUMS` in dl/t450_src (3 files) | 0 |
| `sh scripts/t1593_run.sh results/t1593` | 0 |
| `sh scripts/t1593_run.sh <scratch>` | 0 |
| `cmp` of each of the seven outputs between the two folders | 0 |

Outputs: `blind.tsv`, `recount.json`, `recount.out`, `drift_seeds.tsv`, `checks.csv`, `checks.out`,
`effects.tsv`. The drift seed runs use `-B -s -P` with PYTHONHASHSEED set, because `-I` ignores it.
