# T791 plan

Committed before any real sh shape was joined to a next word. The rule is the filed one (issue #394).

Input: GC2a-n.txt, sha256 `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f`, and the v101 to EVA table of T442b.

## Choices the filed rule leaves open

- Control: the sh side is the units. The ch side is every paragraph word with v101 `1`, no sh code and a next word on the line. A sh word's frame is its EVA spelling with the first sh written ch.
- Control gap: q share of sh minus ch within section x language x frame, Cochran weights. p is one-sided from 10,000 shuffles.
- Gate q: simulated at the real q share of each section x language x word cell, all shapes pooled. The gate reads that share and never a shape with its own next word.
- Gate shapes: the none and plant arms shuffle the real classes within stratification A.
- Gate clustering: per word, page or line, class weights and q log odds each move by their own normal draw with SD 1. The two draws are independent, as in the proposal's counts.
- Plant: +8 points added to the cell's q share for classes 3, 5 and rare.
- Each stratification's 10,000 shuffles are drawn once and reused across gate runs.
- Seeds: Random(791) for the score and the fixture, Random(792) for the gate.

## Beside the rule

Three more gate arms tie the two draws together, so that a word, page or line that favors shapes 3, 5 and rare also favors q. They do not change the gate's verdict.

## Gate result (no real score yet)

Passed as built. Counts of 200 runs:

| Plant | A | B | Both | Bar on both |
|---|---:|---:|---:|---|
| classes 3, 5 and rare +8 points | 175 | 184 | 167 | >= 150 |
| none | 15 | 11 | 5 | <= 20 |
| word clustering, independent | 57 | 12 | 7 | <= 20 |
| page clustering, independent | 8 | 50 | 4 | <= 20 |
| line clustering, independent | 11 | 13 | 3 | <= 20 |
| word clustering, tied | 192 | 8 | 8 | beside |
| page clustering, tied | 11 | 200 | 11 | beside |
| line clustering, tied | 200 | 200 | 200 | beside |

A tie between shape and q at the line level is called by both, every time. Neither stratification holds the line. The proposal's counts drew shape and q independently, so they did not test a tie.

A third stratification C, the line itself, was counted with `scripts/t791_linec.py` (output in `linec.txt`). Of 1,000 plant runs: C 652, A and B 875, all three 617. Of 200 tied-line runs: C 16.

Scoring waits for the coordinator's ruling on C.

## Amendment (ruled before scoring)

The gate above fails on the tied line plant: A and B both call it in 200 of 200. As filed, the test is untestable. Commit 44d2c835 keeps that gate. The coordinator's amended rule (tasks.csv, issue #394):

- C: the same 3-df statistic with class labels shuffled within line, 10,000 shuffles, Random(791).
- Supported needs A, B and C each p <= .05. Refuted is unchanged: B p > .05 with the gate passed. Otherwise undecided.
- Gate: the +8 plant found by A and B in at least 150 of 200. Each tied plant (word, page, line) called by A, B and C together in at most 20 of 200.
- The +8 plant's rate under all three is reported beside.

The ruling does not mention the filed none and independent-clustering arms. They stay, at most 20 of 200 by both A and B.

The new gate uses Random(793) and replaces `gate.json`.

## New gate (still no real score)

Passed. The +8 plant was found by A and B in 171 of 200, and by all three in 127. The none and independent-clustering arms were called by A and B in 3 to 5. The tied word, page and line plants were called by all three in 7, 2 and 7.
