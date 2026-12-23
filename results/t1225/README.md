# T1225: replay of T763

[Issue 828](https://github.com/nmoinvaz/voynich-log/issues/828) · [Plan](plan.md)

**Verdict: supported.** T763's report, rerun unedited on its frozen inventory and the current data,
writes all six tables byte-identical to `results/t763`. All 44 comparisons below match, including every
number in F876.

## Compared numbers

| Source | Number | Logged | Replayed | Same |
|---|---|---|---|---|
| README, F876 | Page opener | 15/196 (7.65%) | 15/196 (7.65%) | yes |
| README, F876 | Paragraph head, A | 16/234 (6.84%) | 16/234 (6.84%) | yes |
| README | Paragraph head, B | 7/475 (1.47%) | 7/475 (1.47%) | yes |
| README, F876 | Paragraph head, pooled | 23/709 (3.24%) | 23/709 (3.24%) | yes |
| README, F876 | T328 paragraph head, pooled | 23/712 (3.23%) | 23/712 (3.23%) | yes |
| README, F876 | Line opener | 29/4023 (0.72%) | 29/4023 (0.72%) | yes |
| README, F876 | Line end | 24/4023 (0.60%) | 24/4023 (0.60%) | yes |
| README, F876 | Word after drawing gap | 2/733 (0.27%) | 2/733 (0.27%) | yes |
| README | Gap positions moved, added, lost | 1, 1, 0 | 1, 1, 0 | yes |
| README, F876 | Extra B @ heads | f84r.37, f84v.42, f84v.46 | f84r.37, f84v.42, f84v.46 | yes |
| README, F876 | IT2a shifted units, all cells | 0 | 0 | yes |
| README, F876 | F084 flagged input, A marked-head | 7/234 | 7/234 | yes |
| README, F876 | F124 flagged input, A page-adjacent | 29/1443 | 29/1443 | yes |
| README, F876 | F159 flagged input, A title | 15/210 | 15/210 | yes |
| README, F876 | F203 flagged input, A second | 16/190 | 16/190 | yes |
| README, F876 | F296 flagged input, All catch | 18/225 | 18/225 | yes |
| README, F876 | F371 flagged input, A page | 11/114 | 11/114 | yes |
| README, F876 | F373 flagged input, A section-H-first | 12/179 | 12/179 | yes |
| README, F876 | F380 flagged input, All plant-page | 10/87 | 10/87 | yes |
| README, F876 | F415 flagged input, All herb-1 | 11/127 | 11/127 | yes |
| README, F876 | Findings above 2% on inputs | F084 F124 F159 F203 F296 F371 F373 F380 F415 | F084 F124 F159 F203 F296 F371 F373 F380 F415 | yes |
| README, F876 | Findings with only another flag | 9 | 9 | yes |
| F876 | F123, F442 among them | yes | yes | yes |
| README | F296 quire-only subset | 0/17 | 0/17 | yes |
| README | F788 cross-break | 8/516 | 8/516 | yes |
| README | F788 first-to-second | 22/669 | 22/669 | yes |
| README | F795 opening (only opening above 2%) | 25/711 | 25/711 | yes |
| README | F795 second-pair (only opening above 2%) | 3/649 | 3/649 | yes |
| README | F795 middle-pair (only opening above 2%) | 4/1459 | 4/1459 | yes |
| README | F795 last-pair (only opening above 2%) | 1/492 | 1/492 | yes |
| README | ZL A opening triples, all | 25/1089 | 25/1089 | yes |
| README | ZL A opening triples, T319 | 5/621 | 5/621 | yes |
| README, F876 | Python scripts inspected | 1110 | 1110 | yes |
| README, F876 | Direct T328 importers | 114 | 114 | yes |
| README | Reader definitions or paths | 693 | 693 | yes |
| README, F876 | Findings examined | 852 | 852 | yes |
| README, F876 | Findings with a candidate script | 730 | 730 | yes |
| README | Linked paths absent | F132 F142 | F132 F142 | yes |
| committed file | positions.csv | identical | identical | yes |
| committed file | counts.csv | identical | identical | yes |
| committed file | finding_audit.csv | identical | identical | yes |
| committed file | scripts.csv | identical | identical | yes |
| committed file | unresolved.csv | identical | identical | yes |
| committed file | flagged.md | identical | identical | yes |

## Commands and exit codes

From the worktree root. `T` is a `git archive` of 5621a759 with `scripts/t763_*.py` from origin/main
copied in. `S` is a scratch folder, `R=$HOME/Source/voynich-research`, `D=$HOME/Source/voynich-log/dl`,
and `P="nice -n 10 python3.14 -I -B scripts/t1225_run.py"`.

| Run | Command | Exit | Result |
|---|---|---:|---|
| Replay | `$P $T results/t1225/replay $R $D/bible scripts $D` | 0 | six tables written |
| Second run | `$P $T $S/run2 $R $D/bible scripts $D` | 0 | same bytes as the replay |
| Fault `gap` | `$P $T $S/fault-gap $R $D/bible scripts $D gap` | 1 | stops at `toy after`, nothing written |
| Fault `edge` | same with `edge` | 1 | stops at `strict bar`, nothing written |
| Fault `rare` | same with `rare` | 1 | stops at `numeric loader`, nothing written |
| Fault `trace` | same with `trace` | 1 | stops at `trace fixture`, nothing written |
| Fault `result` | same with `result` | 1 | stops at `producer fixture`, nothing written |
| Beside: current tree | `$P . $S/current $R $D/bible scripts $D` | 1 | stops at `run at frozen inventory`, nothing written |
| Comparison | `python3.14 -I -B scripts/t1225_compare.py $T $R $D/bible scripts $D` | 0 | 44 compared, 0 different |

Each full run took about 4 s. [Exit log](runs.log).

## Scope

- The inventory half (scripts, tasks and findings) is frozen at 5621a759, as T763's plan sets it. The
  report refuses the current tree, so this replay says nothing about scripts or findings added since.
- The position counts read the current ZL3b-n and IT2a-n, hashed in the plan.
- `scripts/t1225_run.py` only redirects the output folder. No old script was edited.
- No replayed file is over 100 kB. Hashes are in [texts.sha256](replay/texts.sha256).
