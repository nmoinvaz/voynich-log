# T1445 plan: footnotes in the other Dioscorides loaders

Written before any rerun. No footnote-free value had been computed.

## Method

T1402's (`origin/runs/i1005-t1402`, `scripts/t1402_wrap.py`): each outermost `<note>` element
of `dl/dioscorides/dioscorides.xml`, with its content, becomes one space in the raw XML. The
committed loaders then run unchanged. `strip_notes` is copied from that wrapper. The wrapper
serves the text by answering opens of `dioscorides.xml`, so no committed script is edited.

## Tasks, values, calls and tests

| Task | Finding, logged call | Loader path | Dioscorides values | The call changes if |
|---|---|---|---|---|
| T048 | F057 refuted | `t048_055_genres.py` | words, repeat and one-off ratios, in-band flag (`results/t048_055.md:5`) | both ratios fall in the band (0.89-1.60 and 1.00-1.70): a genre then repeats as the Voynich does |
| T055 | F058 refuted | `t048_055_genres.py` | excess (same row) | the excess reaches +2.0% |
| T078 | F078 control-failed | `t078_first_line.py` | chapters, first and later shares, ratio (`results/t078.md:3`) | the ratio reaches 2. The Voynich ratio, 1.98, is under 2, so the call would then be refuted |
| T389 | F454, F455 supported | `t389_panel.py` | the nine stage 1 items (`results/t389/stage1.md`, `stage1_b.jsonl`) | `t389_report.py`, with these nine rows replaced and all others as logged, gives any item another verdict |
| T677 | F767 supported | `t389_panel.py` | paragraphs, lines, classes, eligible pairs, gate, excess, shortages, pair table, same-opening O/E | Dioscorides passes the gate with 3 or more excess pairs |
| T821 | F979 supported | `t389_panel.py` through `t821_wrap.py` | the nine stage 1 items on ZL and on IT2a | either arm, with these rows replaced, gives a T389 item another verdict than logged |
| T834 | F927 undecided | `t834_menzerath.py` | paragraphs, rho, p (`results/t834/controls.csv`) | rho > -.15 or p > .05. Apicius already misses, so the positive control would then fail |
| T843 | F931 supported | `t843_menzerath.py` | paragraphs, rho, p (`results/t843/controls.csv`) | the same test. F931 would then be control-failed |
| T1000 | F1148 supported | replay of T389 | the nine replayed rows | the replay no longer matches its original. Both run the same code on the same text, so the footnote choice cannot separate them |
| T1095 | F1220 supported | replay of T677 | the replayed Dioscorides lines | as T1000 |
| T1266 | F1382 supported | `t1266_texts.py` | the Dioscorides rows of `exact.json` and `draws.json` | the footnote-free recount disagrees with the footnote-free T677 rerun |
| T1373 | F1459 supported | `t1373_blind.py` | blind count and share (`results/t1373/blind.csv:10-11`) | a deciding row or F150 uses the blind value |

## Not on the list

- T081 imports only `ratio` from `t078_first_line.py`; its control is Macer.
- T1116 recounts T834's gate, which reads no Dioscorides text.
- Scripts that import `t389_panel.py` for Voynich or Timm texts only (T481, T646, T683, T686,
  T689 to T694, T718, T719, T802, T809, T917, T1097) print no Dioscorides value.
- T1264 reads `stage1_a.jsonl`, which holds no Dioscorides row.
- T1402 covered the `t153_odd.py` tasks.

## Rerun and judging

Each value is first recomputed with footnotes kept and compared with the logged figure, printed
figures as text and stored floats within 1e-9. A value that does not reproduce leaves that task
undecided. Then the footnotes are removed and the task's test above is applied. A moved number
alone changes no call.

## Run conditions

- `env -i PYTHONHASHSEED=0 nice -n 10 python3.14 -s -P -B`, one process at a time. `-I` would
  ignore `PYTHONHASHSEED`, so `-s -P` with an emptied environment replaces it.
- Standard library only. `t834`, `t843` and the T677 chain import numpy at module level. The
  wrapper puts a placeholder in its place that fails on any call.
- T834 and T843: the committed `dios` loader is called, and rho and its permutation p are
  recomputed in the standard library with the wrapper's own draws, since numpy draws them in
  the committed test.
- The whole set runs twice and the outputs are compared byte for byte.

## Verdict (the issue's rule)

supported if any call changes; refuted if every call stands.
