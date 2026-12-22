# T648 plan: does STRUCTURE.md say more than its findings support?

Issue #257. Audited file: STRUCTURE.md at fc35a60 (unchanged at eda5bc3).

**Hypothesis.** Some statements outrun, contradict or predate the finding they cite.

**In scope.** The diagram and its caption, the ten structure items, the calibration table, prior work, both measurement tables, the page-level facts, "How a scribe would arrive at it", the model section, the ruled-out table and the open table. The changelog is out of scope, but is used to find later corrections.

**Unit.** One row per checkable claim: a sentence, or a clause when a sentence cites several findings. Table rows count as one statement each.

**Procedure, in this order.**
1. Does the cited finding or task exist? A statement citing only a task is checked against all findings of that task.
2. Do the numbers match the finding, and the result file where the finding is silent? Check the A / B order and the unit (z, O/E, points, bits).
3. Is the wording as strong as the verdict? Exploratory, undecided and control-failed must not read as established. Refuted must not read as proof of the opposite.
4. Is a caveat missing that would change how a reader takes it?
5. Does a later finding correct it? Search all findings that name the cited finding or task.

**Classes.** supported, overstated, outdated, number differs, no source. One class per statement: the first that applies in the order no source, number differs, outdated, overstated. Rounding is not a difference.

**Control.** A script with a fixed seed writes a copy with 10 made-up errors of four kinds: number changed, verdict strengthened, correction removed, citation changed to a wrong or missing finding. The change list is kept apart from the copy. The same procedure runs on the copy. Under 8 of 10 caught: the audit is not reliable. The same agent makes the changes and checks the copy, so this measures the procedure, not an independent reader.

**Abstain.** Where neither finding nor result file settles a statement, class it no source and say what was looked at. Errors in findings.csv are noted apart, not fixed (T483).
