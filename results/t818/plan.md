# T818 plan: do six questioned verdicts follow their own rules?

Records audit. Nothing is rerun. No score, gate or solver is run. findings.csv and tasks.csv are read, not edited.

## Hypothesis

T803 (F905) and T804 (F906) question six logged verdicts. F709, F793 and F860 may differ from the
literal output of their rule. F741, F759 and F791 are logged refuted although their gates failed or
could not reach the claimed size. AGENTS.md line 39 requires, for a refutation, a test able to see
the effect.

## Units

F709 (T633), F793 (T494), F860 (T768), F741 (T458), F759 (T618), F791 (T634). Fixed by the task.

## Procedure, fixed before opening any result file for these six

1. Quote the rule from tasks.csv (column `rule`) and any amendment dated before scoring in the
   task's plan.md. The GitHub issue is not available on this sprite; an amendment known only from
   the issue is reported as "not visible here".
2. Quote the deciding numbers from the result files, with file:line.
3. Apply the rule literally, in clause order: gate clause, control clause, then the verdict clauses.
   A clause that cannot be evaluated from the files is reported as such, never filled in.
4. Class (one per item):
   * matches: the logged verdict equals the literal verdict.
   * differs: the literal verdict is another word; state it.
   * rule silent: the rule has no clause that reaches the case (for example a failed gate with no
     stated outcome, or a bar with no verdict beyond it); state what is missing.
5. For F741, F759 and F791 the question has two parts: (a) what the rule gives literally, and (b)
   whether the refutation meets AGENTS.md line 39 (a gate able to see the claimed size). Part (b)
   uses the T803 definition (plant within 10% of claimed size, detection at the bar).
6. Recommend, without editing, a verdict and a one-line caveat per item. The coordinator decides.

## What would favor the hypothesis

At least one of F709, F793, F860 is class differs or rule silent, or at least one of F741, F759,
F791 has a literal verdict other than refuted or lacks a gate by (5b).

## What would refute it

All three of the first group match, and all three of the second group have a literal verdict of
refuted and a gate by (5b).

## Abstention

If a deciding number is not in any file, the item is "undecided: number missing", with the file
searched. No statistic is scored, so no control applies. The check that can fail is the literal
re-application: the script recomputes each literal verdict from the numbers it parses in the result
files, and the report states any item where the parse disagrees with the logged number.

## Exploratory

Anything noticed after reading the files (secondary issues, wording of caveats) is labeled
exploratory in items.csv.
