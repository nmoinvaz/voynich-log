# T1227 comparison

## Numbers in T771's README, plan and F863

| Where | Number | Quoted | Replay | Result |
|---|---|---|---|---|
| README, F863 | call, ZL3b B | neither | neither | same |
| README, F863 | offset reuse O/E | 1.282 | 1.282 | same |
| README, F863 | index reuse O/E | 1.173 | 1.173 | same |
| README, F863 | difference d | +0.110 | +0.110 | same |
| README, F863 | 95% interval of d | [-0.041, +0.263] | [-0.041, +0.263] | same |
| README, F863 | ZL3b B gates, offset and index | 19 and 20 | 19 and 20 | same |
| README, F863 | IT2a B d | +0.069 | +0.069 | same |
| README | IT2a B interval | [-0.078, +0.204] | [-0.078, +0.204] | same |
| README | IT2a B gates | 20 and 20 | 20 and 20 | same |
| README | ZL3b A gates, offset and index | 14 and 16 | 14 and 16 | same |
| README | IT2a A gates, offset and index | 10 and 13 | 10 and 13 | same |
| README, F863 | both A calls | untestable, untestable | untestable, untestable | same |
| README | planted d, ZL3b B offset plant | +0.29 | +0.28 | rounded twice, exact value 0.284808 |
| README | units with both neighbors | 7,084 | 7,084 | same |
| README, F863 | O/E at offset -1 | 1.22 | 1.22 | same |
| README | O/E at offset | 1.28 | 1.27 | rounded twice, exact value 1.274687 |
| README, F863 | O/E at offset +1 | 1.15 | 1.15 | same |
| README | O/E at index | 1.15 | 1.15 | same |
| README | exact hits, offset | 94 | 94 | same |
| README | exact expected, offset | 68.9 | 68.9 | same |
| README, F863 | exact O/E, offset | 1.365 | 1.365 | same |
| README | exact hits, index | 90 | 90 | same |
| README | exact expected, index | 75.4 | 75.4 | same |
| README | exact O/E, index | 1.194 | 1.194 | same |
| README | exact d | +0.170 | +0.170 | same |
| README | exact interval | [-0.132, +0.483] | [-0.132, +0.483] | same |
| README | near bin units | 2,147 | 2,147 | same |
| README | near bin offset O/E | 1.278 | 1.278 | same |
| README | near bin index O/E | 1.040 | 1.040 | same |
| README, F863 | near bin d | +0.238 | +0.238 | same |
| README, F863 | near bin interval | [+0.039, +0.456] | [+0.039, +0.456] | same |
| README | far bin units | 4,596 | 4,596 | same |
| README | far bin offset O/E | 1.265 | 1.265 | same |
| README | far bin index O/E | 1.237 | 1.237 | same |
| README | IT2a B near bin d | +0.056 | +0.056 | same |
| README, F863 | beside bin rows | 12 | 12 | same |
| plan.md | ZL3b B units | 7989 | 7989 | same |
| plan.md | ZL3b A units | 2523 | 2523 | same |
| plan.md | IT2a B units | 7686 | 7686 | same |
| plan.md | IT2a A units | 2264 | 2264 | same |

## Quoted from other tasks (not rerun)

| Where | Number | Quoted | Their committed result | Result |
|---|---|---|---|---|
| README | T371 exact hits | 186 | 186 | same |
| README, F863 | T371 exact O/E | 1.51 | 1.51 | same |
| F863 | T922 B units that move, IT2a and ZL3b | 15 to 16% | 15 to 16% | same |

## Expected counts in T771's plan.md

| Cell | Partner and kind | plan.md | Replayed count.json | Rounded |
|---|---|---:|---:|---:|
| ZL3b A | idx both | 130 | 129.4817 | 129 |
| IT2a B | off edit | 260 | 259.4538 | 259 |
| IT2a A | idx exact | 26 | 25.4992 | 25 |

3 of 24 entries differ from the rounded value.

## Files

| File | Comparison | Result |
|---|---|---|
| count.json | bytes | same |
| count.log | bytes | same |
| done.gate_IT2a.txt | exit code | same |
| done.gate_ZL3b.txt | exit code | same |
| done.score_IT2a.txt | exit code | same |
| done.score_ZL3b.txt | exit code | same |
| fixture.log | bytes | same |
| fixture_--mutate=exactonly.log | bytes, script path normalized | same |
| fixture_--mutate=flip.log | bytes, script path normalized | same |
| fixture_--mutate=noindel.log | bytes, script path normalized | same |
| fixture_--mutate=plantswap.log | bytes, script path normalized | same |
| fixture_--mutate=swap.log | bytes, script path normalized | same |
| fixture_--mutate=thr15.log | bytes, script path normalized | same |
| gate_IT2a.json | bytes | same |
| gate_IT2a.log | bytes | same |
| gate_ZL3b.json | bytes | same |
| gate_ZL3b.log | bytes | same |
| report.log | bytes | same |
| repro.json | bytes | same |
| repro.log | bytes | same |
| score_IT2a.json | bytes | same |
| score_IT2a.log | bytes | same |
| score_ZL3b.json | bytes | same |
| score_ZL3b.log | bytes | same |
| t771.svg | bytes | same |
| tables.md | bytes | same |
| done.count.txt | exit code, against fba08726 | same |
| done.fixture.txt | exit code, against fba08726 | same |
| done.fixture_--mutate=exactonly.txt | exit code, against fba08726 | same |
| done.fixture_--mutate=flip.txt | exit code, against fba08726 | same |
| done.fixture_--mutate=noindel.txt | exit code, against fba08726 | same |
| done.fixture_--mutate=plantswap.txt | exit code, against fba08726 | same |
| done.fixture_--mutate=swap.txt | exit code, against fba08726 | same |
| done.fixture_--mutate=thr15.txt | exit code, against fba08726 | same |
| done.repro.txt | exit code, against fba08726 | same |

## JSON values, leaf by leaf

| File | Values | Equal |
|---|---:|---:|
| count.json | 88 | 88 |
| gate_IT2a.json | 514 | 514 |
| gate_ZL3b.json | 514 | 514 |
| repro.json | 8 | 8 |
| score_IT2a.json | 190 | 190 |
| score_ZL3b.json | 190 | 190 |

Script and count.json unchanged since fba08726: yes.
Differences in files, JSON values and quoted numbers: 0.
