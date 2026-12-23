# T1136: replay of T392 (issue #739)

**Verdict: supported.** T392's two scripts, run unchanged, give all four files in `results/t392/` byte-identical. Every F408 number that T392 produces matches. Full replay, no subset.

![T392 control rates, old against replay](t1136.svg)

## Commands

Run by `scripts/t1136_run.sh` at nice 10, one process at a time. Paths are as in [plan.md](plan.md).

| Command | Exit | Time |
|---|---:|---:|
| `python3.14 -I -B scripts/t392_cv_language.py REPO BIB WORK DL results/t1136/replay/t392.md` | 0 | 43 s |
| `python3.14 -I -B scripts/t392_explore.py REPO BIB WORK DL results/t1136/replay/t392_explore.md` | 0 | 42 s |
| `python3.14 -I -B scripts/t1136_compare.py REPO BIB WORK DL > results/t1136/compare.out` | 0 | |
| `python3.14 -I -B scripts/t1136_graph.py` | 0 | |

## Files and numbers

`cmp` checks every number in `results/t392/`, since all four files match to the byte. The second table checks what F408 states.

| File | sha256 (first 16) | Byte-identical |
|---|---|---|
| t392.md | 47e11b9eeee8415c | yes |
| t392_explore.md | 58be83a1338dac91 | yes |
| run.log | 7b0bab3715740e2f | yes |
| explore.log | 30ee5aba9c235dee | yes |

| Number | Stated | Replay | Match |
|---|---|---|---|
| full: own first | 77% | 77% | yes |
| full: own top 3 | 86% | 86% | yes |
| core: own first | 62% | 62% | yes |
| core: own top 3 | 71% | 71% | yes |
| full: own JSD q95 | .48 | .48 | yes |
| Italian coded, own rank (full) | 39 | 39 | yes |
| Spanish coded, own rank (full) | 19 | 19 | yes |
| plain full: first / top 3 | 99% / 99% | 99% / 99% | yes |
| plain core: first / top 3 | 99% / 100% | 99% / 100% | yes |
| ZL A midline, 1st | French .186 | French .186 | yes |
| IT A midline, 1st | French .201 | French .201 | yes |
| ZL B midline, 1st | Lithuanian .283 | Lithuanian .283 | yes |
| IT B midline, 1st | Lithuanian .287 | Lithuanian .287 | yes |
| A nearest three (ZL midline) | French, Spanish, Esperanto | French, Spanish, Esperanto | yes |
| B nearest two (ZL midline) | Lithuanian, Italian | Lithuanian, Italian | yes |
| A core, 1st (ZL / IT2a) | French / French | French / French | yes |
| B core top three, any order (ZL) | Cabecar-NT, Croatian, Romani-NT | Cabecar-NT, Croatian, Romani-NT | yes |
| B core top three, any order (IT2a) | Cabecar-NT, Croatian, Romani-NT | Cabecar-NT, Croatian, Romani-NT | yes |
| languages | 78 | 78 | yes |
| held-out words each | 40000 | 40000 | yes |
| Voynich units in the key | 28 | 28 | yes |
| verdict cells control-failed | 4 | 4 | yes |

22 numbers, 4 files, 0 differences

## The one F408 number from another task

| Number | Stated | Committed `results/t391/t391.md` | Match |
|---|---|---|---|
| Latin vowel-first share, plain -> homophonic | .29 -> .71 | .291 (line 24) -> .709 (line 34) | yes |

It is T391's, so it was not rerun here. T1038 replayed T391 byte-identical (F1117).

## Notes

- F408's runner-up languages follow ZL. In IT2a midline, A runs French, Esperanto, Spanish and B runs Lithuanian, Quichua, Italian. T392's report already shows this, and these ranks carry no weight.
- F408's `.19-.20` and `.28-.29` are the first-place JSD across the two layouts.
- bible-corpus (commit 44e5fca) was fetched after T392 ran, and T392 records no corpus commit. The identical output shows no difference that reaches the report.
- No replayed file is over 100 kB, so there is no `texts.sha256`.
- No old script was changed or patched. No solver call.
