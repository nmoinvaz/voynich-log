# T1184: replay of T785 (#787)

**Supported.** Every decisive number in `results/t785` and F882 reproduces. All tables that do not depend on `Vietnamese.xml` or hash order are byte-identical. Two text slips in `results/t785/rows.md` and `tables.md` are listed below; neither touches F882.

Full replay, no subset. Scripts unchanged; none of them or their imports differs from db35ce71.

## Commands and exit codes

```sh
scripts/t1184_run.sh results/t1184/replay /private/tmp/claude-501/t1184    # exit 0
```

| Step | Calls | Exit |
|---|---:|---:|
| `t785_run.sh unpatched`, 16 jobs, one per call | 16 | 0 |
| `t785_run.sh rare`, 16 jobs | 16 | 0 |
| `t785_run.sh unpatched-discard` and `rare-discard`, t123 and t127 | 4 | 0 |
| `t785_heads.py`, both readings | 2 | 0 |
| `t785_planet_posthoc.py`, both readings | 2 | 0 |
| `t127` without `Vietnamese.xml`, four readings | 4 | 1, the same crash T785 had |

One job at a time at `nice -n 10`; `t363_cribs` has one pool worker. Python 3.14.7 (T785: 3.14.10), numpy. Research checkout 816e49d8. No solver.

## Files not byte-identical to `results/t785`

| Replayed file | Difference |
|---|---|
| `*/t127.md` in all four readings | The first 20 lines (T127, T128) are identical. The replay adds 17 lines (T129, T092), because `Vietnamese.xml` is now present. `novn/*/t127.md` is byte-identical to the original |
| `*/t127.log` in all four readings | No traceback now; a timing line instead |
| `novn/*/t127.log` | Same traceback; Python patch version, script and temp paths, `~` for the home directory |
| `unpatched/t156.md`, `rare/t156.md` | Line 46, the printed dict: floats differ by at most 1.3e-15. All tables identical |
| `unpatched/t201.md`, `rare/t201.md` | Lines 26 and 51: floats differ by at most 2.2e-16. Lines 32, 33, 35: the two T203 label p values (hash order, declared not decisive) |
| `posthoc/planet_ZL_*.log` | One extra first line: the wrapper's shell trace. Timing |
| Other `*.log` | Elapsed seconds and script paths only |
| `rare.out`, `unpatched.out` | Not replayed: empty stdout captures of T785's launcher |

| T203 label p | T785 | Replay |
|---|---:|---:|
| unpatched, Latin natural o- / Voynich | .4153 / .9315 | .4233 / .9245 |
| rare, Latin natural o- / Voynich | .3958 / .9170 | .4188 / .9150 |

`heads_*.json`, both posthoc `.md` and `.out`, and every other `.md` are byte-identical.

## Compared numbers

Logged is F882, `rows.md` or `tables.md`. Replayed is read from `results/t1184/replay`.

| Finding | Number | Logged | Replayed | Match |
|---|---|---|---|---|
| F084 | gallows share A / B, unpatched | 82% of 234 / 87% of 467 | same | yes |
| F084 | rare A / B | 83% / 87% | same | yes |
| F084 | other line starts A / B; mid-line A / B | 8 / 10%; 14 / 6% | same | yes |
| F124 | unpatched-discard A; B | 4.9 vs 12.3; 8.1 vs 14.4 | same | yes |
| F124 | rare-discard A; B | 4.9 vs 12.2 (0.40); 8.0 vs 14.4 (0.56) | same | yes |
| F124 | current reader, unpatched A; B | 4.7 vs 12.2 (0.39); 8.3 vs 14.5 (0.58) | same | yes |
| F124 | current reader, rare A; B | 4.7 vs 12.0 (0.39); 8.2 vs 14.4 (0.57) | same | yes |
| F159 | unpatched A; B | 50.7 vs 63.0 (203); 51.2 vs 77.2 (443) | same | yes |
| F159 | rare A; B | 46.7 vs 61.8 (210); 50.6 vs 77.1 (445) | same | yes |
| F203 | unpatched A; B; gaps | 17.1 vs 15.4; 17.6 vs 10.6; 1.7, 7.0 | same | yes |
| F203 | rare A; B; gaps | 19.1 vs 15.8; 17.8 vs 10.6; 3.3, 7.2 | same | yes |
| F203 | B other first-line words, unpatched / rare | 14.6 / 14.7% | same | yes |
| F296 | unpatched next page; random | 5, 25 of 225; 45, 286 of 4457 | same | yes |
| F296 | rare next page; random | 5, 23; 41, 274 | same | yes |
| F296 | quire ends | 0/17, 0/17 | same | yes |
| F371 | top page-first word A / B | 3% pchor / 4% tchedy | same, both readings | yes |
| F373 | first-word tops at most 5%; AH last daiin | 12% | same, identical table | yes |
| F380 | Voynich page / other heads | .046 / .052 (z -0.2) | same, both readings | yes |
| F380 | Pliny unpatched; rare | .230/.021 (4.1); .230/.029 (4.0) | same | yes |
| F380 | Dioscorides | .250/.081 (3.5); .250/.063 (3.8) | same | yes |
| F380 | Macer | .167/.067 (1.3); .167/.000 (2.8) | same | yes |
| F380 | Latin Bible | .115/.155; .115/.148 | same | yes |
| F415 | test 1 core z ZL / IT2a, unpatched; rare | 2.4/2.2; 2.5/2.2 | same | yes |
| F415 | D (bar), ZL unpatched; rare | -.141 (+1.31); -.156 (+1.33) | same | yes |
| F415 | planted formula z, ZL unpatched; rare | 59.5/65.1/55.3; 58.7/61.4/73.1 | same | yes |
| F415 | Bible z ZL core/whole, unpatched; rare | 2.6/0.4; 2.5/0.5 | same | yes |
| F415 | Pliny core z, unpatched; rare | 7.3; 7.2 | same | yes |
| F415 | test 9 K (CI), midpoint unpatched; rare | -.006 (-.018, +.005), +.059; +.058 | same | yes |
| F415 | test 7 mean g, ZL | .01 | same | yes |
| F415 | test 4 ZL unpatched; rare | refuted, -1.3 / 0.0; control-failed, Latin whole z 3.8 | same | yes |
| F415 | test 4 post hoc, gate lifted | -1.3, 0.0, refuted | same | yes |
| F415 | abab planted, unpatched ZL and IT2a | 40-44, 28-31 | same | yes |
| F415 | abab planted, rare ZL and IT2a | 35-44, 29-31 | 35-44, **28-29** | slip 1 |
| F415 | abab Voynich, rare ZL | 5 vs 2.3 (z 1.8) | same | yes |
| F415 | ab_ends overlap whole / core | .53 / .57 | same | yes |
| F442 | B ZL K (p), unpatched; rare | -3 (.48); -1 (.49) | same | yes |
| F442 | B IT2a K (p) | +33 (.68) | same, both readings | yes |
| F442 | planted fade p, A unpatched; rare; B | .079; .27; .0002 | same | yes |
| F442 | unplanted Latin p, B unpatched; rare | .77; .031 | same | yes |
| F442 | B page heads recto / verso | .064 / .052 | same | yes |
| F123 | A; B; hymns | 0.1 vs 0.5 (.27); 0.5 vs 0.8 (.66); 2.1 vs 1.4, 1.48, p .159 | same | yes |
| reader check | A page-first; B page-first; A-H paragraph-first moved | 11/114; 4/82; 12/179 | same | yes |
| F882 | IT2a identical under both readings | yes | T386 `.md` and T413f IT2a rows identical | yes |

## Text slips in T785's files

1. `results/t785/rows.md:26` gives the rare abab planted range as "35-44 and 29-31". T785's own outputs give 29 in ZL (`results/t785/rare/t386_abab_ZL3b-n.md:8`) and 28 in IT2a (`results/t785/rare/t386_abab_IT2a-n.md:8`), so the second range is 28-29. 31 is the unpatched ZL value. The row is exploratory with no decision rule.
2. `results/t785/rows.md:28` says the F123 producer prints identical tables under both readings. Only its T126 table (F123's) is identical. T124's Voynich B share is 0.14% unpatched and 0.15% rare (`results/t785/unpatched/t123.md:14`, `rare/t123.md:14`), and T125's Voynich rows differ (lines 24-25). `tables.md:11` states it correctly.

## Beyond T785's scope, seen in its outputs

`rare/t201.md:64` (T205 section, byte-identical on those lines in T785's run) reads 1 of 540 language x scheme pairs passing the repeat screen under the rare reading, against 2 unpatched, and marks "Verdict changes? YES". T785's rows and F882 do not mention it.

## Note

Commits before this one hold the home directory path inside `replay/run.log`.
