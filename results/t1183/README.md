# T1183: does T778 reproduce on a replay of its own scripts? (issue #786)

## Verdict: supported

T778's committed scripts, run unchanged on the current data, give the same numbers. All 3,772 JSON values and `tables.md` cells
are equal, and `t778.svg` is byte-identical. F870's values reproduce, but its text misrounds one bound (below).

## Files (results/t778 against results/t1183/replay, `plan.md` and `README.md` left out)

| Result | Files |
|---|---:|
| byte-identical | 18 |
| done files, same but clock time | 6 |
| mutation logs, same but traceback path and line | 8 |
| differs or missing | 0 |

The traceback line numbers moved because T778's mutation logs came from the script at c6b074e3. Its later edit (77cdee4a)
touched `run_report` only. All eight error messages match. The replay also keeps done files for count, report and fixtures,
which T778 did not commit. No replayed file is over 100 kB, so there is no `texts.sha256`.

## Scored numbers

| Item | T778 | Replay |
|---|---|---|
| ZL3b restart A+B: units (included) · D · 95% interval | 181 (171) · +0.718182 · +0.406541 to +0.966412 | 181 (171) · +0.718182 · +0.406541 to +0.966412 |
| ZL3b restart A: units (included) · D · 95% interval | 147 (139) · +0.479906 · +0.139511 to +0.723808 | 147 (139) · +0.479906 · +0.139511 to +0.723808 |
| ZL3b restart B: units (included) · D · 95% interval | 34 (26) · +0.087492 · -0.635809 to +0.517927 | 34 (26) · +0.087492 · -0.635809 to +0.517927 |
| ZL3b before a gap: units (included) · D · 95% interval | 144 (132) · +0.255469 · +0.019719 to +0.501253 | 144 (132) · +0.255469 · +0.019719 to +0.501253 |
| ZL3b line start, same pages: units (included) · D · 95% interval | 108 (99) · +1.326008 · +1.001369 to +1.582281 | 108 (99) · +1.326008 · +1.001369 to +1.582281 |
| ZL3b gate, prefix plant: called prefix / lexical / below | 20 / 0 / 0 · mean D +2.049514 | 20 / 0 / 0 · mean D +2.049514 |
| ZL3b gate, lexical plant: called prefix / lexical / below | 0 / 20 / 0 · mean D -0.067109 | 0 / 20 / 0 · mean D -0.067109 |
| ZL3b call | prefix | prefix |
| IT2a restart A+B: units (included) · D · 95% interval | 190 (181) · +0.732174 · +0.464636 to +1.006375 | 190 (181) · +0.732174 · +0.464636 to +1.006375 |
| IT2a restart A: units (included) · D · 95% interval | 161 (152) · +0.430298 · +0.184981 to +0.683476 | 161 (152) · +0.430298 · +0.184981 to +0.683476 |
| IT2a restart B: units (included) · D · 95% interval | 29 (21) · +0.143811 · -0.731735 to +0.494973 | 29 (21) · +0.143811 · -0.731735 to +0.494973 |
| IT2a before a gap: units (included) · D · 95% interval | 160 (147) · +0.233950 · -0.000928 to +0.496220 | 160 (147) · +0.233950 · -0.000928 to +0.496220 |
| IT2a line start, same pages: units (included) · D · 95% interval | 102 (89) · +1.439572 · +1.088552 to +1.725786 | 102 (89) · +1.439572 · +1.088552 to +1.725786 |
| IT2a gate, prefix plant: called prefix / lexical / below | 20 / 0 / 0 · mean D +2.090603 | 20 / 0 / 0 · mean D +2.090603 |
| IT2a gate, lexical plant: called prefix / lexical / below | 0 / 20 / 0 · mean D -0.080632 | 0 / 20 / 0 · mean D -0.080632 |
| IT2a call | prefix | prefix |

## Every other compared number

| File | Holds |
|---|---|
| `compare.csv.gz` | all 3,772 JSON values and `tables.md` cells, T778 against replay |
| `files.csv` | the result for each file |
| `quoted.md` | 59 phrases and rows from T778's README, plan and F870, rebuilt from the replay (58 found), and 7 prose claims (7 hold) |

## One wording slip in F870

F870 gives the IT2a A-only interval as "+.19 to +.68". The lower bound is 0.184981 in `results/t778/score_IT2a.json` and in the
replay, which rounds to +.18. T778's `tables.md:61` prints +0.185, so it was rounded twice. The bound stays above 0 and no call
changes. `findings.csv` (line 871) is not edited.

Also: the count table's last column in `tables.md` is headed "Line-start units in included strata" but holds restart units.

## Process claims in F870

`git log` shows plan and counts at c6b074e3 (06:18:39), gates at 45200b9d (06:19:47) and scores first committed at 77cdee4a
(06:21:43). `plan.md` changed only two table headings after c6b074e3.

## Commands and exit codes

`scripts/t1183_run.sh`, then `python3.14 -I -B scripts/t1183_compare.py` (exit 0). Full commands are in `plan.md`.
The mutations are meant to exit 1.

| Step | Exit | Seconds |
|---|---:|---:|
| fixture | 0 | 1 |
| fixture_--mutate=lowgate | 1 | 0 |
| fixture_--mutate=nostrat | 1 | 0 |
| fixture_--mutate=nolen | 1 | 0 |
| fixture_--mutate=noleave | 1 | 0 |
| fixture_--mutate=dflip | 1 | 0 |
| fixture_--mutate=gateb | 1 | 0 |
| fixture_--mutate=swapplant | 1 | 0 |
| fixture_--mutate=adjacent | 1 | 1 |
| count | 0 | 0 |
| gate_ZL3b | 0 | 0 |
| gate_IT2a | 0 | 1 |
| score_IT2a | 0 | 0 |
| score_ZL3b | 0 | 0 |
| beside_ZL3b | 0 | 0 |
| beside_IT2a | 0 | 0 |
| report | 0 | 0 |
| graph | 0 | 0 |
