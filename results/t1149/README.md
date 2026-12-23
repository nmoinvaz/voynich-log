# T1149: does T470 reproduce on a replay of its own scripts?

**Verdict: supported.** All 132 compared values in the four gate files are equal, the six control files are byte-identical, and every F563 number reproduces.
T470's own verdict (control-failed) stands on the replay. No decoding of the manuscript.

## Scope

- Full replay, no subset. No T470 script patched or copied.
- Solver built in this worktree, last solver commit 73d38a1c (same `solver/` tree as 0edb968c, T989). `VOYNICH_APPROX` unset.
- Excluded from comparison: wall and CPU seconds.
- T470's two long-sign gate files predate the `solved_check` field. The two letters-only files hold it, and it is equal.
- F563's -3.2 is a round figure. The four long-sign solves score -3.18 to -3.28 in both T470 and the replay.
- `plan.md` says four control file pairs. There are three pairs, six files; all six are compared.
- T470's `gate_16m32.log` lacks the verdict lines that the current script prints. The other three logs are identical.

![Letters read, T470 and replay](t1149.svg)

## F563 numbers

| F563 number | F563 | Replay | Same |
|---|---|---|---|
| Long signs per language | 20 / 20 | 20 / 20 | yes |
| Symbols in the alphabet | 42 / 42 | 42 / 42 | yes |
| Letters read, 8 x 4M, Latin / Italian | .121 / .173 | .121 / .173 | yes |
| Letters read, 32 x 16M | .062 / .120 | .062 / .120 | yes |
| Letters only, 32 x 16M | .180 / 1.000 | .180 / 1.000 | yes |
| Truth score, Latin | -2.18 | -2.18 | yes |
| Words round-tripped | 30000 / 30000 | 30000 / 30000 | yes |
| Model order | 4 | 4 | yes |
| Solved score, long signs (F563 says -3.2) | -3.2 | -3.178 to -3.280 | same scores as T470 |
| Solved score recomputed equals the solver's | match | largest gap 4.8e-11 over 8 solves | yes |

## Gate files, every field

### gate_4m8.jsonl

| Field | Latin T470 | Latin replay | Italian T470 | Italian replay | Same |
|---|---|---|---|---|---|
| kind | gate | gate | gate | gate | yes |
| layout | B | B | B | B | yes |
| moves | 4000000 | 4000000 | 4000000 | 4000000 | yes |
| restarts | 8 | 8 | 8 | 8 | yes |
| order | 4 | 4 | 4 | 4 | yes |
| A | 42 | 42 | 42 | 42 | yes |
| ends | et um us is it in em am nt es | et um us is it in em am nt es | re to no la di ti il ra ro li | re to no la di ti il ra ro li | yes |
| pairs | er qu te ti tu en re ra di on | er qu te ti tu en re ra di on | er on an or co te el de io se | er on an or co te el de io se | yes |
| acc | 0.12130209752111142 | 0.12130209752111142 | 0.17269987081957802 | 0.17269987081957802 | yes |
| sym_acc | 0.10561511150942746 | 0.10561511150942746 | 0.15025763391776464 | 0.15025763391776464 | yes |
| truth_score | -2.182784771739595 | -2.182784771739595 | -2.1168540856145377 | -2.1168540856145377 | yes |
| long_share | 0.24201018990273274 | 0.24201018990273274 | 0.193905908820221 | 0.193905908820221 | yes |
| real.score | -3.2803454727 | -3.2803454727 | -3.1790396604 | -3.1790396604 | yes |
| real.types | 894 | 894 | 870 | 870 | yes |
| real.known | 0.9598028187653014 | 0.9598028187653014 | 0.9566929133858267 | 0.9566929133858267 | yes |
| real.text | 400 chars, sha 66a52ed71cb1 | 400 chars, sha 66a52ed71cb1 | 400 chars, sha d26a5eb5f4be | 400 chars, sha d26a5eb5f4be | yes |

### gate_16m32.jsonl

| Field | Latin T470 | Latin replay | Italian T470 | Italian replay | Same |
|---|---|---|---|---|---|
| kind | gate | gate | gate | gate | yes |
| layout | B | B | B | B | yes |
| moves | 16000000 | 16000000 | 16000000 | 16000000 | yes |
| restarts | 32 | 32 | 32 | 32 | yes |
| order | 4 | 4 | 4 | 4 | yes |
| A | 42 | 42 | 42 | 42 | yes |
| ends | et um us is it in em am nt es | et um us is it in em am nt es | re to no la di ti il ra ro li | re to no la di ti il ra ro li | yes |
| pairs | er qu te ti tu en re ra di on | er qu te ti tu en re ra di on | er on an or co te el de io se | er on an or co te el de io se | yes |
| acc | 0.06190866830735576 | 0.06190866830735576 | 0.12027412906910337 | 0.12027412906910337 | yes |
| sym_acc | 0.02137120402605908 | 0.02137120402605908 | 0.07929591589722308 | 0.07929591589722308 | yes |
| truth_score | -2.182784771739595 | -2.182784771739595 | -2.1168540856145377 | -2.1168540856145377 | yes |
| long_share | 0.24201018990273274 | 0.24201018990273274 | 0.193905908820221 | 0.193905908820221 | yes |
| real.score | -3.2601034143 | -3.2601034143 | -3.1776174058 | -3.1776174058 | yes |
| real.types | 894 | 894 | 870 | 870 | yes |
| real.known | 0.9598028187653014 | 0.9598028187653014 | 0.9566929133858267 | 0.9566929133858267 | yes |
| real.text | 400 chars, sha e379e0c53be7 | 400 chars, sha e379e0c53be7 | 400 chars, sha 67d5f08763f9 | 400 chars, sha 67d5f08763f9 | yes |

### exploratory_plain_4m8/gate_4m8.jsonl

| Field | Latin T470 | Latin replay | Italian T470 | Italian replay | Same |
|---|---|---|---|---|---|
| kind | gate | gate | gate | gate | yes |
| layout | B | B | B | B | yes |
| moves | 4000000 | 4000000 | 4000000 | 4000000 | yes |
| restarts | 8 | 8 | 8 | 8 | yes |
| order | 4 | 4 | 4 | 4 | yes |
| A | 23 | 23 | 22 | 22 | yes |
| ends | (none) | (none) | (none) | (none) | yes |
| pairs | (none) | (none) | (none) | (none) | yes |
| acc | 0.14931625411113034 | 0.14931625411113034 | 0.05536332179930796 | 0.05536332179930796 | yes |
| sym_acc | 0.14931625411113034 | 0.14931625411113034 | 0.05536332179930796 | 0.05536332179930796 | yes |
| truth_score | -1.8856769168113499 | -1.8856769168113499 | -1.8998943618051767 | -1.8998943618051767 | yes |
| solved_check | -2.6350230864052087 | -2.6350230864052087 | -2.7843391585648716 | -2.7843391585648716 | yes |
| long_share | 0.0 | 0.0 | 0.0 | 0.0 | yes |
| real.score | -2.6350230864 | -2.6350230864 | -2.7843391586 | -2.7843391586 | yes |
| real.types | 829 | 829 | 833 | 833 | yes |
| real.known | 0.9556342221928141 | 0.9556342221928141 | 0.9561304836895388 | 0.9561304836895388 | yes |
| real.text | 400 chars, sha 4496c43edaea | 400 chars, sha 4496c43edaea | 400 chars, sha f7a9dc9b40ab | 400 chars, sha f7a9dc9b40ab | yes |

### exploratory_plain_16m32/gate_16m32.jsonl

| Field | Latin T470 | Latin replay | Italian T470 | Italian replay | Same |
|---|---|---|---|---|---|
| kind | gate | gate | gate | gate | yes |
| layout | B | B | B | B | yes |
| moves | 16000000 | 16000000 | 16000000 | 16000000 | yes |
| restarts | 32 | 32 | 32 | 32 | yes |
| order | 4 | 4 | 4 | 4 | yes |
| A | 23 | 23 | 22 | 22 | yes |
| ends | (none) | (none) | (none) | (none) | yes |
| pairs | (none) | (none) | (none) | (none) | yes |
| acc | 0.17971265362644973 | 0.17971265362644973 | 0.9996193771626297 | 0.9996193771626297 | yes |
| sym_acc | 0.17971265362644973 | 0.17971265362644973 | 0.9996193771626297 | 0.9996193771626297 | yes |
| truth_score | -1.8856769168113499 | -1.8856769168113499 | -1.8998943618051767 | -1.8998943618051767 | yes |
| solved_check | -2.5942168941628685 | -2.5942168941628685 | -1.8997863480461776 | -1.8997863480461776 | yes |
| long_share | 0.0 | 0.0 | 0.0 | 0.0 | yes |
| real.score | -2.5942168942 | -2.5942168942 | -1.899786348 | -1.899786348 | yes |
| real.types | 829 | 829 | 833 | 833 | yes |
| real.known | 0.9556342221928141 | 0.9556342221928141 | 0.9561304836895388 | 0.9561304836895388 | yes |
| real.text | 400 chars, sha f6c71707d7e1 | 400 chars, sha f6c71707d7e1 | 400 chars, sha 0e2f29e38359 | 400 chars, sha 0e2f29e38359 | yes |

## Control files

| File | T470 sha256 | Replay sha256 | Bytes | cmp |
|---|---|---|---:|---|
| control_Latin.lines.jsonl | 9f6653a1c9a597b8 | 9f6653a1c9a597b8 | 618971 | identical |
| control_Italian.lines.jsonl | 74f9812728389366 | 74f9812728389366 | 604403 | identical |
| exploratory_plain_4m8/control_Latin.lines.jsonl | bed7a6eb199c7077 | bed7a6eb199c7077 | 594103 | identical |
| exploratory_plain_4m8/control_Italian.lines.jsonl | d289a3df4d0b706d | d289a3df4d0b706d | 597547 | identical |
| exploratory_plain_16m32/control_Latin.lines.jsonl | bed7a6eb199c7077 | bed7a6eb199c7077 | 594103 | identical |
| exploratory_plain_16m32/control_Italian.lines.jsonl | d289a3df4d0b706d | d289a3df4d0b706d | 597547 | identical |

## Reports and logs

| File | Lines T470 | Lines replay | Result with wall and CPU masked |
|---|---:|---:|---|
| t470.md | 37 | 37 | identical |
| exploratory_plain_4m8/t470.md | 14 | 14 | identical |
| exploratory_plain_16m32/t470.md | 14 | 14 | identical |
| gate_4m8.log | 16 | 16 | identical |
| gate_16m32.log | 28 | 30 | every T470 line present in order; replay adds 2 |
| exploratory_plain_4m8.log | 16 | 16 | identical |
| exploratory_plain_16m32.log | 16 | 16 | identical |

## Commands

`scripts/t1149_run.sh`, from `~/Source/voynich-research`. P, R, W and D are defined in `plan.md`.

| Step | Command | Exit | Seconds |
|---|---|---:|---:|
| gate_4m8 | `P R 2 gate` | 0 | 12 |
| gate_16m32 | `P R 2 gate 16000000 32` | 0 | 158 |
| exploratory_plain_4m8 | `T470_NLONG=0 P R/exploratory_plain_4m8 2 gate` | 0 | 9 |
| exploratory_plain_16m32 | `T470_NLONG=0 P R/exploratory_plain_16m32 2 gate 16000000 32` | 0 | 90 |
| report | `P R 2 report` | 0 | 0 |
| checks | `scripts/t1149_checks.py . D/bible - D` | 0 | - |
| compare | `scripts/t1149_compare.py` | 0 | - |
