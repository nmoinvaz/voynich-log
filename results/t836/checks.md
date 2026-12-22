# T836 checks

Machine-readable results are in `checks.csv` (1,099 rows). Groups:

| Check | What it tests | Result |
|---|---|---|
| C1, C1b | 236 ids, one row each, all exist in tasks.csv | pass |
| C2, C7c | every kind C or V row cites a findings.csv line; evidence cue found verbatim in the cited finding | pass |
| C3 | logged verdict in items.csv equals findings.csv | pass |
| C4 | rule fragment is a verbatim slice of the tasks.csv rule | pass |
| C5 | every listed rule word occurs in the rule (T815: in plan.md) | pass |
| C6 | no verdict word among call words | pass |
| C7, C7b | kinds and denominators recomputed from items.csv on disk | pass |
| C8 | sha256 of tasks.csv and findings.csv unchanged | pass |
| C9, C10 | every task with a finding is coded; no code for a task without one | pass |
| Mutant | a wrong cue for T716 makes the run fail one check (`checks_mutant.txt`) | fails as intended |

Failed first-run checks (fixed before the final run, see `plan.md` Amendment B): T634 missing, T631/T753/T756/T761/T764/T830 rule words not in the rule, T815 call word only in plan.md.
