# T1618 plan

Committed before any rerun. The census is in `census.csv` (per script) and `census_findings.csv`
(per finding).

## What the census found

- 43 scripts import `anomaly_map`. They take only `headers`, `one_off` and `rep_score`. None takes
  `odd`, `pos`, `pmi` or the words and model structures.
- The scores leave `anomaly_map.py` only through the JSON it writes. `t153_odd.py`, `t184_192.py`
  (T190) and `t193_200.py` (T195) read the per-word odd score, as do the T1400 recount scripts and
  the artifact page. No finding reads the `pos` or `junc` values.
- `t170_176.py` and `t1432_checks.py` read the repeat fields only.

## Findings to rerun

| Finding | Task | Why | Loader that reproduces the logged values |
|---|---|---|---|
| F148 | T153 | odd against other words, A and B pooled | brace letters deleted |
| F149 | T153 | Voynich herbal rows (the control decides the logged call) | brace letters deleted |
| F152 | T155 | any-flag share and T153's conclusions | committed |
| F192 | T190 | top 5% of A and B pooled | committed |
| F197 | T195 | top 5% of A and B pooled | committed |
| F1491 | T1400 | says F192's and F197's calls follow | committed |
| F1544 | T1402 | says F149 reads refuted without the footnotes | committed |

F149's logged call rests on the Dioscorides control, which uses no Voynich score. It is rerun
because its Voynich rows are printed and F1544 reads a call from them.

## How each logged value is reproduced

From the worktree root, `scripts/t1618_run.py` runs:

- the map: `anomaly_map.build`, checked byte for byte against `artifact/data.json`
- F148, F149, F152: `scripts/t153_odd.py` on that map, checked against `results/t153.md` (committed
  loader) and `results/t153_before_ligature_fix.md` (brace letters deleted in `zl_lines` and
  `raw_words`)
- F192: `t184_192.t190(data)`, against `results/t184_192.md`
- F197: `t193_200.t195(data)`, against `results/t193_200.md`
- F1544: `t153_odd.py` with `t1402_wrap.strip_notes` applied to the Dioscorides file

A logged value that does not reproduce is reported, and its finding is not rescored.

## The fix

`anomaly_map.py` is imported unchanged. `build()` keeps its tables in loop locals, so no default
argument can be added from outside. `scripts/t1618_bind.py` traces `build`'s frame and, right after
each `model[L]` is stored, replaces its three functions with copies of the same code objects closed
over fresh cells holding that language's tables. No formula is rewritten.

`scripts/t1618_tiny.py` checks on a four-page toy file that A scores change, B scores do not, and
the fixed A scores equal a separate A-only computation.

## Calls

| Finding | Own rule applied to the corrected values |
|---|---|
| F148 | supported while odd words carry each flag it names (any, IT differs, alternative, ligature) more often than other words; T153 sets no number for this part |
| F149 | control p >= .01: control-failed; else supported if herbal p < .01, otherwise refuted |
| F152 | made while T153's calls agree between the two loaders |
| F192 | supported if p < .01 |
| F197 | supported if p < .01; refuted (just p and f) if p >= .05; else undecided |
| F1491 | both calls of F192 and F197 follow |
| F1544 | F149 as above on the footnote-free control; T1402 supported if at least one call changes |

T1618 is supported if at least one call crosses, refuted if none does.
