# T802 plan (written before any check was run)

**Question.** For the 33 findings T793 flags (F888) other than F811, F814, F864 and F870, does the producer's IT2a arm, where it has one, take its drawing gaps from IT2a's own `<->` marks?

**Scope.** Code audit. No score, gate or solver is run. `findings.csv` is not edited. Each producer is read from the script that wrote the finding's result file down to the file it opens. Docstrings are not evidence.

**Per item, recorded.**
1. Does the finding's producer have an IT2a arm (a run on IT2a-n.txt)?
2. File, reader and marks: which loader opens the file, and which mark makes a gap (`<->`, or another).
3. Gap source: IT2a's own marks, ZL positions applied to IT2a words, gaps dropped (read as a space), or no IT2a arm.
4. For arms on IT2a's own marks: the first IT2a gap per line from that loader against T793's literal IT2a alignment (`results/t793/alignment.csv`), by the T797 method.
5. T793's change counts (`flagged.csv`) for the finding.

**Favors "the arm reads IT2a's own gaps":** the loader gets IT2a-n.txt and builds the gap flag from `<->` in that file; first-gap indexes equal T793's.

**Refutes it for an item:** the loader takes gap positions from ZL3b (or a ZL-built list) and reads IT2a only at those positions, or the loader discards `<->`.

**Decision rule.** An item is listed as resting on ZL's gaps alone if (a) it has no IT2a arm, or (b) its IT2a words are read at ZL's positions. An item whose IT2a arm discards gaps for some sub-items and reads own marks for the rest is listed as mixed, with the sub-items named. Any agreement check that differs from T797's counts is reported as found, not forced.

**Not decided here.** Whether any finding changes. T793's change counts only measure how far IT2a moves ZL's frozen units.
