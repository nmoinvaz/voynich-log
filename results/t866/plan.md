# T866 · Drawing gaps in direct transcription readers

Audit #468 at 69a33373, with the coordinator's scope clarification. Leave earlier files unchanged.
Inspect the Python scripts for direct IVTFF token parsers, including loaders outside the initial list.
Exercise their token cleaning on a<->b, a.<->b and a<~>b in context. Capture the boundary before
length, alphabet and sample filters. Use isolated source fragments when a script has side effects or
combines parsing and scoring. Check marked separators, bare joins, a dot, a mutation and the complete
issue shortlist. Distinguish character streams, already segmented inputs, metadata, variants designed
to join, delegated readers, non-IVTFF cleaning and source patch strings. Exclude decoding studies.

Commit the fixture table before any score rerun. Inventory tilde-only joiners separately with affected
input positions on f34r and finding links through the import graph. No tilde-only reruns. Distinguish
potential import exposure from confirmed effects. Document label and character invariants.

For direct substantive <-> joiners only, in scratch read both <-> and <~> as word separators. Hold all
other cleaning, decision thresholds, seeds, stored gates and controls fixed. Use the original Voynich
score paths and no new controls. Preserve a stop before scoring. Report findings without a rerun and
why, including unavailable inputs, scores exceeding 30 minutes, and label samples without gaps.
Separate published versus corrected headlines and use the original decision rule. Supported if any
rerun changes verdict, refuted if none does. Supply proposed caveats as id,text CSV for coordinator
review. No ledger changes.
