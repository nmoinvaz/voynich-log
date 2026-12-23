# T1451 plan: recount of T1017's boundary census

Issue #1054. Written before any count. No manuscript statistic is judged and nothing is decoded.

## Inputs read so far

results/t1017/README.md, plan.md, fixture.txt, T1017's row in tasks.csv and F1110. Census,
inventory, combined, consumers, positions, summary and the T1017 scripts stay closed until this
recount's census is committed and pushed.

## Deciding rows (README first row, snapshot 27b5db70)

| Row | Value |
|---|---:|
| IVTFF readers, shared readers included | 101 |
| Any fixture join | 100 |
| Drawing or comma join | 69 |
| Drawing join | 60 |
| Comma join | 21 |
| Nonzero net in some cell | 62 |

Supported if all six match. Refuted if one differs and the difference is T1017's error, shown with
a concrete script. Undecided if a check cannot run.

Non-deciding: later additions, full range, options set aside, T800-T1007 alone, the real-mark
table, the T974 table, path counts and finding exposure.

## Finding readers

1. Take every scripts/ file numbered t800 to t1007 at 27b5db70 (and the additions at 0c2b0cd8).
2. Follow imports, file-based loading, exec and subprocess calls to other committed scripts,
   transitively.
3. In that closure, search for IVTFF input (data names, locator patterns, boundary marks) and read
   the hits. A reader is a distinct script file with its own code that turns IVTFF text into words
   or tokens. A shared file reached from the range counts once.
4. A script that only calls another file's parser is a consumer, not a reader. Metadata-only use,
   character streams that emit no words, work on already split words and decoding work are out.

## Classifying

Marks: `<->`, `<~>`, comma, `<$>`. Values: space (boundary kept), join (neighbors fused, or left
as one field), drop (record or marked material lost without fusing). A reader with several paths
or an option joins a mark if any path does; option-only joins are flagged.

Where a parse function can be taken from the file without running the script, run it on
results/t1017/fixture.txt, and on each mark alone against dot and abutting controls, in a
subprocess with a timeout. Otherwise read the code and cite file:line, labeled `read`.

## Nonzero cell test

Inputs: dl/ivtff ZL3b-n.txt and IT2a-n.txt, pages with $L=A and $L=B. For each joining reader,
count tokens from its own parse of the file as is, and of the same file with all of its joined
marks replaced by a word space. Nonzero if any of the four counts differs.
