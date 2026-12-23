# T1239: does T810 reproduce on a replay of its own scripts?

Verdict: **supported.** T810's scripts, run unchanged on the current data, reproduce every decisive number.
The six gate files, score.json, tables.md, t810.svg and the six gate logs are byte-identical (4,204 of 4,204
JSON leaves). All 37 numbers quoted in T810's README and F895 match. The result is still control-failed with
no panel scored.

Issue #842, plan in `plan.md` (committed before any run). Replayed files in `replay/`; none is over 100 kB,
so there is no `texts.sha256`. No script failed and the solver is not called.

## One non-decisive mismatch: the seed-811 pilot

The committed script at seed 811 (ZL3b base) does not give two of the pilot ranges quoted at
`results/t810/plan.md:21`:

| Quantity | Quoted | Replay (`replay/pilot811/gate_ZL3b_base.json`) |
|---|---|---|
| held-out draws right | 88-92% | 88-92% |
| 30% mix detected of 20, B + A | 6-12 | 6-17 |
| 30% mix detected of 20, A + B | 1-15 | 1-15 |
| Apicius outside both by size | 48-70% | 47-73% |

`results/t810/plan.md:20` and `results/t810/README.md:33` repeat the Apicius range. No pilot output or pilot
code is committed, so the cause is unknown. One guess, a pilot that ran before bracket words were resolved,
was tested with a scratch copy and does not fit (B + A 6-15, A + B 0-15, Apicius 45-63%). The pilot is not
part of T810's result. Its pooled Apicius figure in the replay is 61%, below the 80% line, so the README's
point that the pour start moves Apicius across that line holds.

## A note on F895's wording

F895 says "80% detection needs about 50% replaced". That holds for B draws with A words at all three sizes
shown. A draws with B words need 90% at 45 and 96 words, as T810's README states. The replay gives the same.

## Commands and exit codes

`sh scripts/t1239_run.sh`, then `python3.14 -I -B scripts/t1239_compare.py`. The expanded commands are in
`plan.md`.

```
selftest exit 0
gate ZL3b trim exit 0
gate ZL3b base exit 0
gate ZL3b merge exit 0
gate IT2a base exit 0
gate IT2a trim exit 0
gate IT2a merge exit 0
gates exit 0
score exit 0
report exit 0
pilot811 exit 0
compare exit 0
```

Changes from T810: `scripts/t1239_report.py` is a sed copy of `t810_report.py` with the output folder
redirected. `plan.md` and `plan.sha256` were copied into `replay/` as inputs for the score phase.

Change to the compare script after the first compare: removed a pooled pilot row that the quoted text does
not state, and reformatted the Pliny row. No match or mismatch on a quoted number changed.

## Every compared number

### Files

| File | Bytes (T810) | Bytes (replay) | cmp | JSON leaves |
|---|---:|---:|---|---:|
| gate_ZL3b_base.json | 22229 | 22229 | identical | 772 of 772 |
| gate_ZL3b_trim.json | 15241 | 15241 | identical | 533 of 533 |
| gate_ZL3b_merge.json | 20689 | 20689 | identical | 720 of 720 |
| gate_IT2a_base.json | 22213 | 22213 | identical | 771 of 771 |
| gate_IT2a_trim.json | 17529 | 17529 | identical | 611 of 611 |
| gate_IT2a_merge.json | 22205 | 22205 | identical | 771 of 771 |
| score.json | 997 | 997 | identical | 26 of 26 |
| tables.md | 1788 | 1788 | identical | - |
| t810.svg | 35979 | 35979 | identical | - |
| logs/gate_ZL3b_base.log | 35 | 35 | identical | - |
| logs/gate_ZL3b_trim.log | 35 | 35 | identical | - |
| logs/gate_ZL3b_merge.log | 36 | 36 | identical | - |
| logs/gate_IT2a_base.log | 35 | 35 | identical | - |
| logs/gate_IT2a_trim.log | 35 | 35 | identical | - |
| logs/gate_IT2a_merge.log | 36 | 36 | identical | - |

### Quoted numbers

| Source | Quantity | Quoted | Replay | Full values | Match |
|---|---|---|---|---|---|
| README, F895 | held-out A draws right, % | 87-94 | 87-94 | 87.250 to 93.500 | yes |
| README | held-out B draws right, % | 88-93 | 88-93 | 88.400 to 93.250 | yes |
| README | held-out run means, % | 90-91 | 90-91 | 89.773 to 91.363 | yes |
| README | sizes per run | 19-28 | 19-28 |  | yes |
| README, F895 | Vulgate placed by size, % | 88-97 | 88-97 | 87.650 to 96.750 | yes |
| README | Vulgate run means, % | 91-94 | 91-94 | 90.873 to 94.384 | yes |
| README, F895 | Pliny run means, % | 95 | 95 | 94.682 to 95.087 | yes |
| README, F895 | sizes with 30% mix seen both ways | 0 | 0 |  | yes |
| README, F895 | testable sizes, all runs | 0 | 0 |  | yes |
| README, F895 | 30% B + A detected of 20, all runs | 3-17 | 3-17 |  | yes |
| README, F895 | 30% A + B detected of 20, all runs | 0-20 | 0-20 |  | yes |
| README | Apicius outside both pooled, ZL3b_base, % | 83.5 | 83.5 | 83.534 | yes |
| README | Apicius outside both pooled, ZL3b_trim, % | 56 | 56 | 56.034 | yes |
| README | Apicius outside both pooled, ZL3b_merge, % | 72 | 72 | 72.210 | yes |
| README | Apicius outside both pooled, IT2a_base, % | 57 | 57 | 57.382 | yes |
| README | Apicius outside both pooled, IT2a_trim, % | 53 | 53 | 52.866 | yes |
| README | Apicius outside both pooled, IT2a_merge, % | 67 | 67 | 66.573 | yes |
| F895 | runs below 80% pooled | 5 | 5 |  | yes |
| F895 | Apicius pooled, the failing runs, % | 53-72 | 53-72 | 52.866 to 72.210 | yes |
| README | Apicius pooled, all runs, % | 53-84 | 53-84 | 52.866 to 83.534 | yes |
| README, F895 | Apicius by size, % | 43-98 | 43-98 | 42.950 to 97.500 | yes |
| README | mix table n=45 ba: 10/20/30/50/70/90%, gated of 20 | .14 .22 .51 .87 .99 1.00 10 | .14 .22 .51 .87 .99 1.00 10 |  | yes |
| README, F895 | smallest fraction seen in 80%, n=45 ba | 0.5 | 0.5 |  | yes |
| README | mix table n=45 ab: 10/20/30/50/70/90%, gated of 20 | .07 .07 .17 .38 .74 .98 3 | .07 .07 .17 .38 .74 .98 3 |  | yes |
| README, F895 | smallest fraction seen in 80%, n=45 ab | 0.9 | 0.9 |  | yes |
| README | mix table n=96 ba: 10/20/30/50/70/90%, gated of 20 | .10 .28 .49 .98 1.00 1.00 10 | .10 .28 .49 .98 1.00 1.00 10 |  | yes |
| README, F895 | smallest fraction seen in 80%, n=96 ba | 0.5 | 0.5 |  | yes |
| README | mix table n=96 ab: 10/20/30/50/70/90%, gated of 20 | .09 .10 .17 .31 .71 .99 5 | .09 .10 .17 .31 .71 .99 5 |  | yes |
| README, F895 | smallest fraction seen in 80%, n=96 ab | 0.9 | 0.9 |  | yes |
| README | mix table n=245 ba: 10/20/30/50/70/90%, gated of 20 | .17 .39 .69 1.00 1.00 1.00 16 | .17 .39 .69 1.00 1.00 1.00 16 |  | yes |
| README, F895 | smallest fraction seen in 80%, n=245 ba | 0.5 | 0.5 |  | yes |
| README | mix table n=245 ab: 10/20/30/50/70/90%, gated of 20 | .33 .45 .60 .95 1.00 1.00 10 | .33 .45 .60 .95 1.00 1.00 10 |  | yes |
| README, F895 | smallest fraction seen in 80%, n=245 ab | 0.5 | 0.5 |  | yes |
| README | reference pages A, B | 114, 82 | 114, 82 |  | yes |
| README | untagged panels, ZL3b_base | 27 | 27 |  | yes |
| README | untagged panels, IT2a_base | 27 | 27 |  | yes |
| README, F895 | verdict | control-failed, scored False | control-failed, scored False |  | yes |

### Pilot numbers quoted in plan.md (seed 811, not decisive)

| Quantity | Quoted | Replay | Full values | Match |
|---|---|---|---|---|
| held-out draws right, % | 88-92 | 88-92 | 88.300 to 92.500 | yes |
| 30% mix detected of 20, ba | 6-12 | 6-17 |  | NO |
| 30% mix detected of 20, ab | 1-15 | 1-15 |  | yes |
| Apicius outside both by size, % | 48-70 | 47-73 | 46.900 to 73.200 | NO |

Decisive differences: 0.
