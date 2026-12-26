# T1824 structure citation check plan

This is a read-only build check at d844f075. No manuscript score applies.
Run the controls before reading the main citations against the ledger.

## Decision rule

Report each hit in document order with a one-based line and column.
Exit 1 for any hit, 0 for none. Leave the inputs unchanged.

- Check each explicit uppercase T or F number against the corresponding
  ledger. Use the numeric task for a lowercase subrun suffix such as
  T123a. Check written range endpoints only. Ignore embedded strings.
- For a parenthesized task and finding separated by a comma, check that
  the finding belongs to the named task. Allow whitespace and line wraps.
  Do not infer pairs from prose or independent lists.
- Flag a cited finding when its row explicitly directs the reader to an
  existing higher-numbered finding as a correction or replacement. Accept
  correction lists, corrected by or in, replaced by, superseded by and
  equivalent direct wording. Show all such targets at each citation.
  Exclude bare cross-references, refinements, backward links and pointers
  that name only a task.
- Treat task citations as result references unless the adjacent text
  explicitly describes planned, running or otherwise unfinished work.
  Check those mentions for existence too. Flag result references unless
  their task is done. Do not infer a task citation from a finding alone.

## Controls and verdict

Use a temporary copy outside the checkout. Plant a missing task, missing
finding, wrong owner, forward correction and unfinished result. Require
the exact diagnostics and exit 1. Report this positive control first.
Test replacement and grouped correction links. Require a clean copy
with a valid pair, ordinary links, a backward reference and work in
progress to exit 0. Require incomplete input to exit 2.

Abstain on unreadable or malformed inputs, duplicate ledger IDs or
failed controls. Run twice. Pass only if reports and exits match byte
for byte. List every main hit without editing the cited document or
the ledgers. The build verdict is independent of the citation verdict.
