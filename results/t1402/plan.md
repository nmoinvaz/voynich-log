# T1402 plan: Dioscorides footnotes and logged calls

Written before any rerun. No footnote-free value of any rule had been computed.

## Footnote markup

`dl/dioscorides/dioscorides.xml` (TEI) marks footnotes as `<note type="footnote">` elements: 4,433 of them, 4,432 typed `footnote` and one typed `footnte`. There is no other note type, no self-closing note and no chapter marker inside a note. Three notes are nested inside another. Notes can be told apart from body text.

"Without notes" means each outermost `<note>` element, with everything inside it, is replaced by one space in the raw XML before the committed loader's own steps run. Nothing else changes. `<add>` and `<del>` outside notes stay.

## Audited tasks and Dioscorides values

A task's ledger number and its report section number differ for T200 (report section T199).

| Task | Finding, logged call | Script, report | Dioscorides values and logged figures |
|---|---|---|---|
| T094 | F154 control-failed | `t093_094_145_146_148.py`, `results/t093_094_145_146_148.md` | label types, share on >= 2 chapters, other types, share, per band: 1: 70, 0.0%, 17,694, 0.0%; 2-3: 178, 59.0%, 6,595, 71.2%; 4-9: 295, 83.4%, 3,132, 96.5%; 10+: 128, 99.2%, 1,751, 100.0%; bands >= 10 points lower: 2 |
| T153 | F149 control-failed (F148 uses no Dioscorides value) | `t153_odd.py`, `results/t153.md` | title words 834; odd at title 6.0%; odd elsewhere 5.0%; hapax 8.4% and 10.5%; p 0.11 |
| T154 | F150 refuted (F151 uses no Dioscorides value) | `t154_initials.py`, `results/t154.md` | chapters 834; title word recurs 60.2% |
| T177 | F179 undecided | `t177_183.py`, `results/t177_183.md` | pages 352; types 280; median 0.89 |
| T179 | F181 supported | `t177_183.py`, `results/t177_183.md` | types 1,249; with a neighbor 62.2% |
| T200 | F202 control-failed | `t193_200.py`, `results/t193_200.md` (T199) | second words 834, one-off 5.8%; other 168,221, one-off 10.5% |
| T215 | F218 refuted | `t215_217_218.py`, `results/t215.md` | four tuning rows (beta, gamma, edge, near repeats), the two Dioscorides columns of both trait tables, and both untuned-miss rows |
| T226 | F225 control-failed (F226 uses no Dioscorides value) | `t226_langs.py`, `results/t226.md` | Greek column: +0.085, +0.304, -0.060, +0.018, +0.049, +0.023 |
| T228 | F228 control-failed | `t227_228.py`, `results/t228.md` | normalizer +0.151; Greek column: 0.48, 1.84, 1.18, 0.07, 0.31, 0.23; top column |

## How a call is judged

Each rule is the one in `tasks.csv`, applied to the footnote-free Dioscorides values. All other inputs are taken as logged. A call changes only if the rule then gives a different finding status. A moved number alone does not.

| Task | The call changes if |
|---|---|
| T094 | the control passes: labels >= 10 points lower in at least 3 of 4 bands. The Voynich row (0 bands) then decides |
| T153 | the control passes: Dioscorides p < 0.01. Part 2 then reads the logged Voynich herbal p |
| T154 | the Dioscorides recurrence is no longer above the highest logged Voynich herbal recurrence (14.7%), so the name check no longer separates them. The decoration rule uses no Dioscorides value |
| T177 | for A or B, the Voynich median is no higher than the higher of Latin and Dioscorides, and both generators sit >= 0.05 above it |
| T179 | some language is no longer >= 10 points below the Voynich |
| T200 | the control passes: second words' one-off share >= 10 points above other words' |
| T215 | a Dioscorides column matches all 7 untuned traits in both A and B |
| T226 | all three controls pass: coded Pliny's top two are the Latin models, coded Italian ranks Italian first, the twin's gains are all <= 25% of the Pliny control's best |
| T228 | all three controls pass: coded Pliny ranks a Latin model first, coded Italian ranks Italian, coded German ranks German |

## Reproduction

Each value is first recomputed with notes kept and compared with the logged figure as printed. A task with any mismatch is marked undecided and the others go on. `-I` leaves string hashing random, and `Model4` with k = 3 orders tied stems by set iteration, so T215's k = 3 values may not reproduce.

The whole set runs twice and the two outputs are compared byte for byte. A run that would take over 20 minutes is not started and is listed as not run.

## Verdict (the issue's rule)

supported if at least one logged call changes; refuted if none does; undecided if the footnote markup cannot be told from body text, or if the wrapper cannot reproduce a logged value.

## Not audited

- T093, T145, T146, T148, T178, T180 to T183, T193 to T198, T217, T218 and T227 share scripts with the tasks above but use no Dioscorides value.
- T155 (F152) reran T153 and T154. Their calls are judged above.
- Other Dioscorides loaders do not go through `t153_odd.py`. They are listed in the README.
