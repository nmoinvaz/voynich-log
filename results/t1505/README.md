# T1505: recount of T700, item 11 (F and G by hand)

**Verdict: supported** under the issue's frozen rule. The support is weak on one point: which of hands 1 to 3 pass the
F gate depends on the random draws, and my single recount draw passed none of them.

## The conflict to know about

- The issue judges a control gate decided by one draw by the 4 SE count rule. All gate counts pass it (ZL F, hands
  1 to 3: T700 19, 18, 19; recount 14, 15, 15). The counts match, so T700's gates and its item 11 call stand.
- plan.md set testable flags and calls to match exactly. That was tighter than the issue's rule. Under it the recount
  returns untestable for ZL F, and these rows fail. They stay marked FAIL in checks.csv. The tolerance is unchanged.
  Read by plan.md alone, the verdict would be refuted: ZL F hand 1 has 14 of 20, under 16.

## Numbers

- Lines and n for every group, pooled and per-hand F and G: exact match.
- Pooled: ZL G -.115 (n 2273), F .218 (n 2323). IT2a G -.068 (2487), F .179 (2465).
- Every draw-based bar, interval end and gate count is within tolerance, except the four zero-tolerance ends below.
- G passes no hand's gate. Item 9 was not recounted.
- checks.csv: 521 rows, 373 deciding, 10 deciding failures, 1 other.

## Failing checks

| Case | T700 | Recount | Cause |
|---|---|---|---|
| results/t700/gate_ZL3b_F.json:9, 18, 27 (testable) | true | false | plan.md's exact flag; counts pass |
| results/t700/README.md:21, 23 (ZL F and item 11 calls) | shared | untestable | follows from the flags |
| results/t700/score_ZL3b_G.json:52, 53 and score_IT2a_G.json:52, 53 | | differ by under 2e-16 | bootstrap SE is 0 in A without hand 1, so the tolerance is 0 |
| results/t700/README.md:62 (IT2a hand 5 G) | +.41 | +.40 | text slip; score_IT2a_G.json has .4048 |
| results/t700/README.md:40 (hand 4, not deciding) | under 50 lines | 89 lines, 29 of them P0 | text slip |

## How firm the gate is (exploratory, after results)

40 fresh draws of the whole F gate: bar pours, own-word shuffle and 20 trials, at the recount's plant share
(replicates.json). "Own bar" redraws the bar; "T700 bar" keeps T700's.

| Reading | Bar | 0 hands testable | 1 | 2 | 3 |
|---|---|---|---|---|---|
| ZL3b | own | 0 | 3 | 18 | 19 |
| ZL3b | T700 | 0 | 0 | 17 | 23 |
| IT2a | own | 11 | 14 | 14 | 1 |
| IT2a | T700 | 6 | 14 | 15 | 5 |

- ZL F is "shared" by the rule (two or more testable hands, all positive) in 37 of 40 draws. It names all of hands
  1 to 3 in only 19 of 40.
- My recount's bar draw sat high in all three hands (.071, .089, .094 against means .065, .083, .084), which is why
  its single result is in the tail.
- IT2a, which is beside, is untestable in 25 of 40 and testable in two or more hands in 15.

## Blind pass and code check

- Blind pass (blind.json, commit before any reviewed code was read): all n and F and G values matched except the
  line counts of hands 2 and 4. ZL F halves 17, 16, 16 (shared); IT2a untestable.
- The plan strengths were set per reading in the blind pass, against plan.md. Fixed afterwards; ZL is unaffected.
- After the commits I ran t700_hands.py gate and score for G and F into a scratch folder (exit 0, numpy). The four
  score files are byte-identical to the committed ones. The four gate files differ only in the "lines" field and in
  hand 4: the committed script counts P0 lines and skips hand 4, while the committed JSON counts all paragraph lines
  and gates it. The committed code does not regenerate the committed gate files. No call changes.
- The committed loader keeps brace letters, and T700's values reproduce under it. With them deleted, ZL pooled G is
  -.079 (n 2360) and F .209 (n 2400); IT2a is unchanged.
- T389's panel has no F or G function, although the T700 and T1505 task rows say the statistics are computed as it
  computes them. T700's plan.md and README say so themselves.

## Unstated steps

See unstated.csv. The ones that move results: the own-word stream is shuffled once; bars are poured over the whole
reading and drawn once; the plant strengths are set on ZL only; the threshold limit is U(0, 2(mean + 1)); fRos and
lines without a plain word are dropped; a full neighbor must be P0.

## Run

From the worktree root. All exit 0. No value depends on set order.

```sh
python3 -B -I scripts/t1505_recount.py ~/Source/voynich-log/dl ~/Source/voynich-research results/t1505/recount.json
python3 -B -I scripts/t1505_compare.py results/t1505/recount.json results/t700 results/t1505/checks.csv
python3 -B -I scripts/t1505_replicates.py ~/Source/voynich-log/dl ~/Source/voynich-research \
  results/t1505/replicates.json results/t1505/recount.json results/t700
```

Each ran twice with identical output (cmp). Standard library only. The recount takes about 3 minutes.
