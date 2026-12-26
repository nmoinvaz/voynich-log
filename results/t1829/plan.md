# T1829 citation review plan

Review the saved T1824 hits against STRUCTURE.md and findings.csv at
5f7e5eb9. This is an editorial check. No manuscript score applies.
Leave the document and ledgers unchanged.

## Decision rule

Use the reported line, column, original ID and ordered correction IDs
to identify each occurrence. Copy the complete surrounding sentence
and the finding field for each ID. Preserve table rows where they serve
as sentences. Read repeated citations separately, including changelog
entries. Keep both targets of a multiple correction on the same row.

- Keep when the sentence names the correction or already acknowledges
  the change.
- Update when the sentence presents an older value or claim as current.
  Supply wording supported only by the newer finding text. Limit the
  proposal to the affected claim.
- Mark unclear and explain when the correction covers a different part
  of the finding, the context is ambiguous or the text cannot support
  a specific replacement. Do not infer a change from the link alone.

## Controls and verdict

First run a positive control outside the checkout. Require rejection
of an omitted occurrence, a repeated occurrence and a number absent
from the corresponding correction. Check a valid example too. Report
the controls before assessing the real citations.

Require exactly one row per hit, matching source text and locations.
Check numeric tokens in each update against the linked newer finding
text. Treat citation IDs as references, never as evidence for values.
Require a reason for each decision and wording only for updates.

Abstain on missing inputs, malformed source rows, ambiguous locations
or failed controls. Pass only if all checks pass and two runs produce
byte-identical tables, reports and exits. Report commands and totals.
