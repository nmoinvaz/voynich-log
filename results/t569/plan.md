# T569 plan (written before any label length was read)

Question: does the ring-label lengthening (T527, rho +0.1649 on ZL locus order) follow how a transcriber numbered
the labels, or the page?

## Choice of second transcription
IT2a-n (IVTFF 2a, same format as ZL3b-n). Chosen because it is the transcription named in the task, it carries ring
labels with its own locus ids, and `t517.parse` reads its ring runs (type and `@` markers) unchanged. It has no clock
marks, so rings are taken from the ZL ring list (page, type, id set) and the IT2a run with the same type and ids is
read. Only locus ids and label shapes (string similarity) were looked at to choose it; no label length was read.
Other files (checked by the same order count, descriptive only): GC2a-n (v101 alphabet), VT0e-n, RF1b-e, RF1b-er;
CD2a-n and FG2a-n have no zodiac or ring loci.

## Step 1: order count (fixed rule)
For each of the 32 ZL rings, match each ZL label to its IT2a counterpart by id and by best string similarity
(difflib ratio on text with uncertain-reading brackets resolved to the first reading, punctuation dropped). The
IT2a order differs from ZL's when the permutation that sends each ZL label to its best IT2a match is not a cyclic
shift of the identity (ties broken toward identity; a match counts only if it beats the same-id match by .15).
Also report the raw count of off-diagonal matches.

## Decision
- Fewer than 8 rings differ: verdict untestable. Stop; nothing is scored by length.
- 8 or more: on the differing rings compute T527's statistic (`t542.stat(rings, "loc")`, weighted mean Spearman
  rho of glyph count vs position, midranks, unreadable labels dropped) by ZL's order and by IT2a's order, each with
  the same within-ring permutation test (100,000 draws, seed 569, two-sided).
  - Follows the transcriber: each order gives rho > 0 with p < .05 on its own numbering only (the other order not).
  - In the page: both orders agree in sign and p < .05.
  - Else undecided.

## Controls (run first, kept even if failed)
- C0: T527's +0.1649 reproduced on ZL by the imported code.
- C1: a lengthening planted along IT2a's order is found at 90% power. This needs differing rings, so it is run on
  the differing rings if any; if there are fewer than 8 it is run on a synthetic, labeled reorder (an assumed
  reorder of 8 rings) only to say what power the test would have had. Not used for the verdict.

## What would favor "transcriber" over "page"
The strongest alternative is that ZL and IT2a share one numbering inherited from the same source file, so they cannot
separate the transcriber from the page. If both transcriptions number identically, they are not independent on
order and the test cannot say either way. That is the untestable branch.

Mechanism framing: a 15th-century scribe wrote labels round a ring in some physical order; a modern transcriber
numbered them afterward. The test asks whether the length trend follows the scribe's order or the numbering.
