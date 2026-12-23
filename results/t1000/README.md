# T1000: replay of T389

**supported**

Every replayed number reproduces exactly: 134 of 134 rows are identical to T389's on every field but `secs`
(133 panel rows and the exploratory row). No replayed number differs.

The replay covers a subset declared in `plan.md` before the run. The Italian, German, Hebrew and Greek Bibles
(36 of 170 rows) were not replayed. Numbers that need them are marked "partly".

One slip in T389's text, not a replay difference: the Dante drop at equal pairs is 32.9 (36.68 - 3.75), not the
33.0 written at `results/t389/SUMMARY.md` ("42.2 against 33.0") and in F455. 33.0 is the difference of the
rounded values 36.7 and 3.7. `explore.jsonl` holds 32.93 in both runs. The Voynich's drop (42.2) stays larger.

## Panel counts (F454, `verdicts.md`)

"Replayed" counts only the replayed texts. "With logged rows" adds T389's rows for the four Bibles.
`verdicts.md`, `stage1.md` and `stage2.md` rebuilt that way are byte-identical to T389's.

| Item | Logged positive | Replayed | With logged rows | Verdict, logged and replayed | Match |
|---|---:|---:|---:|---|---|
| 1 Three parts | 0/14 | 0/10 | 0/14 | Voynich-specific | partly |
| 2 Junction | 1/14 | 1/10 | 1/14 | Voynich-specific | partly |
| 3 First glyph first | 0/14 | 0/10 | 0/14 | Voynich-specific | partly |
| 4 Stops at pen jumps | 1/19 | 1/15 | 1/19 | Voynich-specific | partly |
| 5 Openings carry no message | 13/18 | 9/14 | 13/18 | generic | partly |
| 6 Vertical echo | 1/19 | 1/15 | 1/19 | Voynich-specific | partly |
| 7 Word is one unit | 8/14 | 4/10 | 8/14 | generic | partly |
| 8 Line-end form | 1/19 | 1/15 | 1/19 | Voynich-specific | partly |
| 10 End lock | 0/19 | 0/15 | 0/19 | Voynich-specific | partly |

On the replayed texts alone, 4 of 5 natural texts in stage 1 split like words (logged: 8 of 9), and 0 of 5
ciphers and generators (logged: 0 of 5). The named positive texts match: Sworn Book (item 2), Hymns (item 4),
Timm in its own lines (items 6, 8).

Voynich rank 1 on all items but 5 reproduces on the replayed texts (of 12; logged of 16). Item 5 is 8 of 12
replayed, 10 of 16 with logged rows.

## Voynich rows (F454, SUMMARY.md)

| Item | Logged | Replayed | Match |
|---|---|---|---|
| 1 both-off minus first-off; best cells | .85 / .54; a2b1 / a1b1 | .85 / .54; a2b1 / a1b1 | yes |
| 2 junction z; same-glyph z | 33.3 / 102.2; -6.8 / -6.8 | same | yes |
| 3 A; B | 6.04 / 3.03; 11.79 / 5.12 | same | yes |
| 4 break z; gap z | -1.3; 1.31 | same | yes |
| 5 combined z | 1.02 | 1.02 | yes |
| 6 peak; z | .053; 7.1 | same | yes |
| 8 m excess; z | +.142; 36 | +.142; 36.2 | yes |
| 10 end lock | .777 | .777 | yes |
| Shuffled Voynich | negative except item 5 | same | yes |

## F455 and the per-item sentences

| Number | Logged | Replayed | Match |
|---|---|---|---|
| Timm own lines, echo; z (Voynich) | +.082; 5.3 (+.053) | same | yes |
| Timm own lines, line-final m; z | +.25; 31 | +.252; 31.4 | yes |
| Voynich and Dante drop at equal pairs | 42.2 / 33.0 | 42.2 / 32.9 (as T389's `explore.jsonl`) | text slip, see above |
| Dante vs Voynich break z (in-line) | 3.7 (36.7); -1.3 (40.9) | same | yes |
| Dante break pairs; Voynich | 3,335; 3,311 | same | yes |
| Hymns break z; in-line | -0.2; 5.0 | same | yes |
| Sworn Book same-glyph z, A / B | -4.7 / -6.2 | same | yes |
| Every natural text reaches junction MI z >= 4 | yes | yes on those replayed | partly |
| Italian same-glyph z, B; A | -6.7; -2.9 | not replayed | - |
| Item 3: natural texts, rest against first | 21-69; 1-18 | 21.2-63.4; 1.4-11.6 | partly (upper ends are Greek) |
| Item 3: Naibbe z at most | 3.9 | 3.9 | yes |
| Item 5 false keys: Latin, Sworn, Timm own, Dante, chant | 3.2, 4.9, 6.5, 12.4, 52 | same | yes |
| Dante echo; z | +.016; 1.3 | same | yes |
| Dante line-end `a`; z | +.019; 5.6 | same | yes |
| End lock: Naibbe; Timm | .743; .712 | same | yes |
| Words: Apicius; Regimen; Hymns | 7.7k; 2,525; 1,571 | 7,685; 2,525; 1,571 | yes |
| Lines: Regimen; hymn lines of 6+ words | 397; 72 | same | yes |

T389's wall times (SUMMARY.md, "Timings") are not compared. F688's later change to the Sworn Book is a
separate task; `voces` is unchanged here, so item 2 is positive on it as in T389.

## Commands

All from the worktree. `scripts/t1000_run.sh` ran T389's three scripts unchanged under
`nice -n 10 uv run -q --no-project --with numpy python -I -B`, one process at a time. No patched copy was needed.

| Command | Exit |
|---|---:|
| `gtimeout 8h scripts/t1000_run.sh` | 0 |
| `t389_panel.py` stage1_a (Voynich, shuffled, Latin Bible, Pliny) | 0 |
| `t389_panel.py` stage2_a (Dante, Timm own lines) | 0 |
| `t389_panel.py` stage2_b (Regimen, Hymns, Gibberish) | 0 |
| `t389_explore.py` | 0 |
| `t389_panel.py` stage1_b (Dioscorides to Tranchedino) | 0 |
| `t389_report.py` | 0 |
| `python3 -I -B scripts/t1000_compare.py` | 0 |

Outputs are in `replay/`; the row comparison is `compare.txt`. The run took 1 h 48 min on a loaded machine
(load average up to 464).
