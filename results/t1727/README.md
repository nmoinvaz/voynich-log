# T1727: independent recount of T801 (eight producers read IT2a's own paragraph marks)

[Plan](plan.md) · [blind.csv](blind.csv) · [checks.csv](checks.csv) · [counts.csv](counts.csv) · [controls.csv](controls.csv) · [run.log](run.log) · script `scripts/t1727_recount.py`

**Verdict: supported.** Every deciding value from T801 (F903) reproduces exactly from the IT2a file alone.
The ZL control rows reproduce only under the reviewed code's conventions, two of which the T801 text leaves unstated.
Under the conventions fixed in plan.md before any count, 6 of 25 deciding rows differ (all ZL control rows); the cause is below.

Rules: exact integer match, no draws, no hash-order dependence (outputs identical over PYTHONHASHSEED 0 to 4).
Positive control passed before IT2a was scored (`controls.csv`: synthetic roles for all three readers and four `{..}` variants,
25 planted merges removed exactly 25 paragraphs in each reader, self comparison 0). One control expectation was wrong on its
first run (second line of a three-line unit is `second`, not `middle`); it was fixed before IT2a was scored.

## Deciding rows (blind.csv, then checks.csv)

| Row | T801 | Mine (plan conventions) | Mine (code conventions) |
|---|---:|---:|---:|
| IT2a P lines / on A/B pages / off | 4,118 / 4,023 / 95 | same | same |
| T625 lines read / skipped | 4,117 / f67r2.51 | same | same |
| Lines read, S and E readers | 4,023 | 4,023 | 4,023 |
| IT2a paragraphs S / T625 / E | 746 / 774 / 744 | same | same |
| E heads A / B | 253 / 491 | same | same |
| T625 section S paragraphs | 298 | 298 | 298 |
| Role differences vs T794 IT2a roles S / E / T625 | 0 / 0 / 1 (f67r2.50) | same | same |
| ZL3b paragraphs S / T625 / E | 712 / 740 / 710 | 716 / 744 / 714 | 712 / 740 / 710 |
| ZL roles vs IT2a, S: compared / differ | 4,022 / 133 | 4,023 / 133 | 4,022 / 133 |
| ZL roles vs IT2a, T625: compared / differ | 4,116 / 133 | 4,117 / 134 | 4,116 / 133 |
| ZL roles vs IT2a, E: compared / differ | 4,023 / 139 | 4,023 / 139 | 4,023 / 139 |

Supporting (not deciding): IT2a paragraphs with a ZL twin 648 / 675 / 644 (match); T705 breaks 550 on IT2a and 516 on ZL3b
(match T801's log and T794); T658 within-paragraph links 3,277 (match). Role differences are zero against T794's IT2a table because
the three readers rebuilt from the stated rule give T794's IT2a roles line for line.

## Unstated steps (plan defects, not failures)

| Step | Plan convention | Code convention | Effect |
|---|---|---|---|
| `fRos` page | read like any page | excluded by the page pattern `f\d+[rv]\d?` (`scripts/t760_heads.py:52`, `scripts/t385_common.py:15`) | ZL gains 11 lines and 4 paragraphs; IT2a has no `fRos` |
| `{..}` in a word | variants V1 raw, V2 deleted, V3 letters without `'` | letters kept with the apostrophe (`scripts/t385_common.py:20-22`), same as my V4 | ZL `f84v.50` `y{c'th}y` fails `[a-z]+` and is dropped in S and T625: one fewer compared line |
| T625 control baseline | T625 reader's own IT2a roles | T794's IT2a roles | `f67r2.50` is `last` in the T625 reader (`f67r2.51` skipped), `middle` in T794; 134 vs 133 |
| `[a:b]` | first alternative | first alternative | none |
| word filter for S reader | applied | applied (`scripts/nulls_hapax_confirm.py:25-26`) | none on IT2a |

V4 and the `fRos` exclusion were chosen after seeing the plan-convention values; the code reading that confirms them came after blind.csv was written.
The "loader as it ran when logged" (letters in `{..}` deleted, V2) does **not** reproduce the ZL control (4,023 and 4,117 compared); the committed loader does.
IT2a has no `{`, `[` markup, so none of this touches the IT2a values.

## Check that is not a recount

After the counts: the eight producers' IT2a path expressions each end in `IT2a-n.txt` and no ZL unit list reaches the paragraph builders
(`t625_cycle.py:81`, `t658_pairs.py:357`, `t705_break.py:166,212`, `t707_position.py:46-47`, `t760_heads.py:239-243`, `t767_head.py:172-173`).
This is a read, not a trace of every run-time open. T774 and T775 inherit T760's `marked` through `J.read` (`t774_jump.py:25-31`).

## Not rebuilt

q above ch 62, T707 edges 717/648/1,420/492, T760 pairs 136/409, T767 626, T774 434, T775 3,265: they need word-level or glyph semantics
beyond the stated rule. Not failures.

## Commands

```sh
cd <checkout> && for s in 0 1 2 3 4; do PYTHONHASHSEED=$s nice -n 10 python3 -B -u scripts/t1727_recount.py dl/ivtff OUT$s results; done   # exit 0 x5, outputs identical
PYTHONHASHSEED=0 nice -n 10 python3 -B -u scripts/t1727_recount.py dl/ivtff results/t1727 results                                    # exit 0, run twice, byte-identical
```
