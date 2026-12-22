# T956 · Hand assignments on f115r

**Supported.** Every paragraph on f115r can be assigned to a single
hand in all three files. The hand changes at the start of paragraph 5,
on f115r.13. No paragraph spans the change.

| Recorded hand | P lines | Paragraphs | ZL3b tokens | IT2a tokens | GC2a tokens |
|---|---|---|---:|---:|---:|
| 2 | 1–12 | 1–4 | 129 | 120 | 137 |
| 3 | 13–45 | 5–13 | 332 | 324 | 360 |
| Both | 45 lines | 13 paragraphs | 461 | 444 | 497 |

The [hand totals](hands.csv) are identical whether assigning individual
lines or requiring complete paragraphs. Every record on this page is
a P record. There are no unresolved lines or flagged settings. The
[paragraph boundaries](paragraphs.csv) agree across the three files.

## Implication for hand studies

A page-level lookup leaves f115r out because its header gives
`$H=@`. The [inline settings](events.csv) supply hand 2 at f115r.1
and hand 3 at f115r.13. Under IVTFF 2.0 section 6.8 each setting applies
to the entire locus and persists until changed or the page ends.
Future paragraph-level samples can use both [runs](runs.csv) without
splitting any paragraph. Whole-page analyses would still need to
account for two hands on one page.

The table counts T442 native tokens, including unreadable forms.
[T689's filtered sample](../t689/plan.md) lists 459 ZL words on
45 lines. These inventories use different token rules. This audit
did not rerun or change any earlier score. The files share a metadata
convention. Their agreement does not independently verify who wrote
the page.

## Checks and replay

The [plan](plan.md) fixes the decision. The [gate](gate.csv) at
3c7c86f0 verified the [T442 inventories and digests](inventory.csv),
T689's B page exclusion and T729's aggregate GC tag count before
assignment. The one-locus delay failed as intended.

Both stages replayed byte for byte. As an additional check after
scoring, verification reads the raw markers on this page without
the assignment state machine. Each paragraph end coincides with
the last line before the next start or the end of the page. The
most recent hand tag at or before each line agrees with the
[locus table](loci.csv). This check shares the files and page
selection with the census.

### Deviations

The first synthetic run stopped before reading the files. The
[failed fixture](failed_fixture.md) expected an undecided result
despite two known hands in one paragraph. At 926c7997 the expected
call was corrected to refuted and the shorter prefix was checked
separately as undecided, with coordinator approval. The assignment
logic and decision rule stayed unchanged.

Run from the branch root. Omit `--verify` to regenerate the selected
stage. The score always verifies the committed gate.

```sh
DATA="$HOME/Source/voynich-log/dl"
nice -n 10 python3 -I -B scripts/t956_gate.py "$DATA" --verify
nice -n 10 python3 -I -B scripts/t956_score.py "$DATA" --verify
```

This synthetic delay must exit nonzero at whole-locus assignment.

```sh
nice -n 10 python3 -I -B scripts/t956_gate.py "$DATA" --mutate=late
```
