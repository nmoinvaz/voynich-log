# T1618: correction census for the late-bound scores in anomaly_map.py

**Verdict: supported, narrowly. One logged call reading crosses its bar, and T1608 had already
found it.** F149 without the editor's footnotes, recorded as refuted in F1544, reads supported
when Currier A words are scored with A's own tables.

No finding's own recorded verdict changes. F149 stays control-failed as logged, and F1544 stays
supported because its audit still has one changed call. The prediction that other findings move
across their bars did not hold: F148, F152, F192, F197 and F1491 keep their calls, though their
values move. If the rule counts only the verdict column of findings.csv, the answer is refuted.

## The bug

`scripts/anomaly_map.py:57-64` defines `odd()`, `pos()` and `pmi()` inside the loop over A and B.
They read the loop's variables when called, after the loop, so A words are scored with B's tables.
`t1618_bind.py` binds each language's own tables and changes no formula.

## The call that crosses

F149 rule: control p < .01, then Voynich herbal title words odd at p < .01. The footnote-free
control passes (12.0% against 4.9%, p 1.1e-15) and uses no Voynich score.

| Herbal title words, committed loader | Title | Elsewhere | p | F149 |
|---|---:|---:|---:|---|
| logged and reproduced | 12.1% | 5.0% | .025 | refuted |
| corrected | 17.2% | 4.9% | .00056 | supported |

With brace letters deleted (the loader behind F149's printed row) it goes from 11.9% against 5.0%
(p .028) to 16.9% against 4.9% (p .00061).

## Calls that hold

| Finding | Quantity | Logged | Corrected | Call |
|---|---|---|---|---|
| F148 | any flag, odd / other | 58.5% / 44.0% | 59.6% / 44.0% | supported |
| F149 | control as logged, p | .11 | .11 | control-failed |
| F152 | any flag, odd words | 60.2% | 60.9% | made |
| F152 | ligature, odd / other | 7.3% / 0.5% | 6.5% / 0.5% | made |
| F192 | first lines vs random line | 6.6% vs 4.8%, p .002 | 7.3% vs 5.0%, p .002 | supported |
| F197 | same, without p and f words | 5.1% vs 4.3%, p .004 | 5.6% vs 4.4%, p .002 | supported |
| F1491 | both calls follow | yes | yes | supported |

F149's Voynich rows are not reached while its control fails. As exploratory values, herbal A moves
from p .085 to .0016, under .01, and herbal B does not move (p .18). `rows.csv` has every row.

## Census

43 scripts import `anomaly_map`. They take only `headers`, `one_off` and `rep_score`. The scores
reach findings through the JSON it writes, read by `t153_odd.py`, `t184_192.py`, `t193_200.py` and
the T1400 scripts. No finding reads the `pos` or `junc` values. See `census.csv` and
`census_findings.csv`.

## Outputs whose A-word scores would change

None of these was edited.

| Field of `artifact/data.json` | A changed | B changed |
|---|---:|---:|
| word `pos` | 3,107 of 11,194 | 0 |
| word `junc` | 9,410 of 11,194 | 0 |
| word `odd` | 11,126 of 11,194 | 0 |
| page `pos`, `junc`, `odd` | 114 of 114 | 0 |

- `artifact/data.json`: the rows above. Repeat fields, `edges` and `place` do not change.
- `artifact/index.html`: word colors and cards on A pages; the Place, Junction, Odd spelling and
  combined rows of the folio map. The map standardizes pages over the whole book, so B pages'
  colors shift too. The figure "words spelled at least 1.5 bits per glyph above their language's
  average" goes from 5.4% to 4.3% (A from 6.9% to 3.6%).
- `results/t153.md` and `results/t153_before_ligature_fix.md`: the cut (+1.54 to +1.41), every
  section with Voynich odd words.
- `results/t184_192.md`, T190 section, and `results/t193_200.md`, T195 section.
- `results/t1400/`: `recount.json`, `recount.txt`, `blind.json`, `checks.csv`, `reviewed_run.txt`.
- Text that quotes the Voynich herbal row: F149's numbers and caveats, F1544, and
  `results/t1402/README.md`.
- T1608's report on `runs/i1211-t1608` already shows both scorings of the herbal row.

The top 5% cut pools A and B, so B words' odd flags change although their scores do not: flagged A
words go from 711 to 458, B words from 1,026 to 1,275.

## Reproduction

Every logged value reproduced before rescoring, and the rebuilt map equals `artifact/data.json`
byte for byte. F148 and F149 reproduce only with brace letters deleted; the one difference from
`results/t153_before_ligature_fix.md` in sections 1 to 3 is a row label (`ligature or odd glyph
dropped` there, `ligature` now). No finding was left unrerun.

Under hash seed 3, `rows.csv` and `map_changes.csv` are byte-identical to the committed ones. The
`t153_*.md` reports match in sections 1 to 3; section 4 reorders tied words, because
`t153_odd.py:117` sorts a set.

Text slips seen: F149's row names `results/t153.md` but prints the values of
`results/t153_before_ligature_fix.md` (T1608 noted it). F149's caveat that the footnote-free call
"becomes refuted" rests on this bug.

From the worktree root, Python 3.14, `<research>` a voynich-research checkout, `<dl>` the download
folder:

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1618_census.py . results/t1618` | 0 |
| `env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1618_tiny.py . <dl> <scratch> > results/t1618/tiny.txt` | 0 |
| `env PYTHONHASHSEED=0 python3.14 -B -s scripts/t1618_run.py <research> <dl> <scratch> results/t1618` | 0 |
| the same with `PYTHONHASHSEED=3` into `<scratch>` | 0 |

The first attempts at the tiny check and the run stopped on wrapper bugs (an import-time argument
and a wrong path to `artifact/data.json`). Both were fixed before any value was written.

## Departures from the plan

None in method. `plan.md` says the fix traces `build`'s frame; that is what ran.
