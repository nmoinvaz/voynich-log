# T817 plan

Committed before any real-text score. The rule is the filed one (issue #420, tasks.csv), with Random(817).

## Inputs

| Text | File | sha256 |
|---|---|---|
| ZL | ZL3b-n.txt | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| IT2a | IT2a-n.txt | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |

## Choices the filed rule leaves open

Sent to the coordinator before this commit and approved as written.

1. `.` is a certain space and `,` a doubtful one. ZL's B lines have no other separator.
2. A pair k words apart counts only if all k spaces between them are certain, in E2 and E3 too.
3. Eligible words, page and position means, cells and the null are T806's, over all eligible words. Commas change which pairs count, nothing else.
4. A gate call is the full supported test: D p <= .05, E1 >= .0475 and D >= E1/2.
5. Joins: the two words at a comma become one, cut into units again. Positions and eligibility are redone and all pairs count.
6. IT2a: all pairs.

## Gate sizes

200 runs each on exchanged words, ZL B.

| Arm | Plant | Calls needed |
|---|---|---|
| match | lag-1 matching across certain spaces only, E1 .07 on the kept pairs | at least 160 |
| split | 1,634 words cut in two, the cuts marked doubtful; ZL's own commas read as certain | at most 20 |
| nothing | none | at most 20 |

The split arm passes almost by construction, since its planted pairs are the ones dropped. It shows that the filter works, not that ZL marked every split. The same arm with those pairs kept is reported to show the plant's size.

Beside, with no bar, as the coordinator asked: the same 1,634 cuts with a quarter of them (408) marked certain, reporting E1 and calls. It shows how much tie unmarked splits would leave.

A split that ZL marked as a certain space is invisible to this test.

## Fixture

Separator flags, pair dropping at all three distances, joining and the cut count are checked on made-up lines. A matching plant shows across certain spaces (E1 .41) and not across doubtful ones (E1 -.01).

## Order

1. Commit this plan, the script and the fixture.
2. Run the gate and commit it.
3. Score only if the gate passes.
