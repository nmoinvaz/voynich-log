# T1770: does the word cut at combining marks change an earlier call?

**Verdict: supported** under the plan's rule. One call changes, in F362. Its cause is an unstable
solver control, which a post hoc check below shows. No decoding of the manuscript; measure only.

`bible_u` cuts words at combining marks. The fixed reader (`scripts/t1770_reader.py`) normalizes to
NFC and keeps letters and marks together. Eleven findings were rerun with their committed scripts and
only the reader replaced. Positive control: pass (`control.md`). With the committed reader, all 11
reproduce their committed files byte for byte. Fixed-reader runs repeat byte for byte at seed 0, and
hash seeds 0 to 4 give identical files. T351 and T359 ran at seed 0 only, as planned.

## The changed call

F362 (T351). Bars: a language is solvable if its control recovers >= 60% of letters. A candidate
needs a share >= .5 with a .2 lead.

| Value | Committed reader | Fixed reader |
|---|---:|---:|
| Arabic control, 200 merges, letters recovered | 88% | 36% |
| Arabic control, 100 merges | 37% | 1% |
| Turkish control, 100 merges | 0% | 96% |
| Best share | 1.11 (Arabic) | 0.20 (Croatian) |
| Next share | 0.20 | 0.19 |
| Solvable controls | 30 of 32 | 30 of 32 |
| Call | candidate decode | refuted |

The joined Arabic letter string is the same under both readers. Only the split between test text and
letter model moves, by 1,582 letters.

### Post hoc: the control is unstable

Run after the scored values were seen. It decides nothing. With the committed reader alone, the
Arabic 200-merge control solves at 3 of 7 split points (`posthoc.md`).

![Arabic control recovery against the split](posthoc.svg)

So the changed call does not show that cut words carried F362's result. It shows that the Arabic
control F362 leaned on passes or fails by chance.

F362 is logged as undecided, and F364 had already refuted its Arabic candidate. The fixed reader
points the same way.

Proposed caveat for F362: "The Arabic 200-merge control is unstable: it solves at 3 of 7 head and
tail splits. With the Bible reader fixed (T1770) it does not solve and no candidate is flagged. The
Turkish 100-merge control goes from 0% to 96%."

## Every deciding value against its bar

| Finding | Value | Committed | Fixed | Bar | Call changes |
|---|---|---|---|---|---|
| F426 | Languages, gibberish, 3 singles at or above V = .777 | 0/79, 0/34, 0/3 | 0/79, 0/34, 0/3 | group reaches at >= 10% | no |
| F426 | Highest language (Malagasy) | .579 | .579 | V = .777 | no |
| F426 | Greek, Hebrew over the median | .522, .518 over .365 | .519, .518 over .361 | both above | no |
| F426 | Sanity | +.095 | +.094 | >= +.03 | no |
| F525 | Designed texts reaching | none | none | MF >= .774 and TPK >= .75 T | no |
| F525 | Korean blocks MF, units | .831, 510 | .831, 510 | units >= 1,902 (ZL), 2,011 (IT2a) | no |
| F408 | Full: own first, top 3 | 77%, 86% | 79%, 86% | >= 70% and >= 90% | no, fails |
| F408 | Core: own first, top 3 | 62%, 71% | 63%, 72% | >= 70% and >= 90% | no, fails |
| F412 | Lowest median h2 at k = 15 | 2.980 | 2.980 | cannot reach if > 2.624 | no |
| F413 | H controls, full and core: own first / top 3 | 100/100, 96/99 | 100/100, 96/99 | >= 70% and >= 90% | no |
| F413 | M controls, full and core: own first / top 3 | 92/92, 92/94 | 95/96, 91/95 | >= 70% and >= 90% | no |
| F413 | Four cells | undecided | undecided | JSD <= q95 and margin | no |
| F421 | Coded asymmetry within .05 of plain | 68 of 78 | 69 of 78 | >= 90% (71) | no, fails |
| F435 | Control | 8 of 10 | 8 of 10 | >= 7 | no |
| F435 | Lowest D, four key and layout pairs | 1.09 to 1.58 | 1.09 to 1.58 | appears at <= .909 | no |
| F519 | R, ZL and IT2a | .873, .864 | .873, .864 | refuted if > .853 | no |
| F519 | Lowest natural R, planted R | .873, .741 | .873, .741 | plant at least .05 below | no |
| F364 | Start agreement | .31 | .31 | survives at >= .8, refuted < .5 | no |
| F364 | Coverage ratio, Voynich and control | 1.48, 2.35 | 1.46, 2.36 | Voynich >= half the control | no |
| F362 | Arabic control, 200 merges | 88% | 36% | >= 60% | **yes** |
| F363 | Voynich mean gain | +.0584 | +.0564 | sets the bar in the next row | no |
| F363 | Highest generated gain | +.0231 | +.0262 | explained if >= half the mean (.0292, .0282) | no |

Full old and fixed values are in `score.md`, and the output files in `old/` and `fixed/`.

## Moves that cross no bar

- F426: Greek moves although its words do not. `t402_end_lock.py` draws every language's windows from
  one random stream, so a changed Bible also redraws those sorted after it.
- F413: Cabecar now leads both B core cells, at .167 and .166. The smallest passing q95 is .129, so
  the cells stay undecided. The full-mode M control's q95 falls from .287 to .241.

## Descriptive checks

They decide nothing (`describe.md`, `score.md`).

- Arabic and Turkish join to the same letter string under both readers. The split moves 1,582 and
  3,755 letters. The other 14 solver languages have the same word lists.
- The language sets picked by T1767, T1768, T1769, T411 and T392 do not change.
- Later copies of T402's table put V at .753 to .790. The fixed reader's top language is .579.

## Not rerun

`stage1.md` lists all 79 findings. The 68 not rerun:

| Class | Findings |
|---|---:|
| Solver on Arabic or Turkish, neither setting the call | 26 |
| Replays, recounts and audits, listed under their source | 26 |
| Own reader | 13 |
| Language selection only | 3 |

## Limits

- Stage 1 matched findings by the 14 names in committed result files.
- F362 shows that an Arabic or Turkish solve can flip when the split moves. The 26 solver findings
  were not rerun, so their Arabic and Turkish rows are not checked.
- `repeat_screen.bible_words` and `t974_zipfshape.py` also cut words at marks. They were not
  replaced.
- The fixed reader also changes Turkish, which the issue does not list: lowercasing a capital dotted I
  leaves a combining dot.

## What the plan got wrong

- The wrapper first rewrote the arguments after importing the project modules, which read them at
  import. The positive control's first run failed on it, before any rerun. Fixed in 6cd4835c.
- The decision rule counts any crossed bar without asking why it was crossed. Under the rule the
  verdict is supported. Read as "did cut words change a sound result", the answer for these 11
  findings is no.

## Commands

`<scratch>` is a work folder outside the repository. Each line's arguments start with
`~/Source/voynich-research ~/Source/voynich-log/dl/bible <scratch> ~/Source/voynich-log/dl`, except
the score and graph scripts. Run under Python 3.14 with `-B -s`; reruns at `nice -n 10`.

| Command | Exit |
|---|---:|
| `scripts/t1770_control.py <args> results/t1770/control.md` | 0 |
| `scripts/t1770_run.py <args> results/t1770 plain` (63 jobs) | 0 |
| `scripts/t1770_run.py <args> results/t1770 solver` (9 jobs) | 0 |
| `scripts/t1770_score.py <scratch> results/t1770` | 0 |
| `scripts/t1770_describe.py <args> results/t1770/describe.md` | 0 |
| `scripts/t1770_posthoc.py <args> results/t1770/posthoc.md`, with `VOYNICH_ANNEAL` set | 0 |
| `scripts/t1770_graph.py` | 0 |
| `scripts/t1770_again.py <args> results/t1770` (second run, `again.md`) | 0 |

`runs.tsv` gives each of the 72 rerun jobs with its command, exit code, seconds and SHA-256. The
solver is `solver/` at 73d38a1c.
