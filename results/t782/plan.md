# T782 plan (issue #385, exploratory, Random(782))

Rule as filed in #385. This file records the groups, the implementation choices and the gate. The gate ran before this file was committed. The full score (`score`) has not run.

## Disclosed draft value

Exploratory. I printed the observed statistic once, in a scratch script, while checking the gate's power from counts. That was before I sent the proposal and before the start comment on #385 (06:39:50 on 2026-12-22). I did not record the clock time.

| Item | Value |
|---|---|
| Reading | ZL3b |
| Pair list | draft list, built from ZL's `# Plant ID` notes |
| Observed | 0.1708 |
| Null mean (sd) | 0.1497 (0.0148) |
| Excess | +.021 |
| p | .07 on 400 draws |

The draft script parsed paragraph loci itself and drew each control pair independently. The final script differs (below), so the final value will differ.

## Units

ZL's `# Plant ID` notes grouped by genus. Herbal pages are pages with header `$I=H`, language A or B, and 40 or more paragraph words (T328 loader, so `[a:b]` takes the first alternative and `{...}` is unwrapped). 127 pages in both readings (95 A, 32 B). Herbal order is file order. Two pages are "apart" by the difference of their herbal order. Pairs closer than 4 herbal pages are dropped.

| Group | Pages | Pairs kept |
|---|---|---:|
| scabiosa | f10r f33v f34r | 2 (f33v f34r adjacent, dropped) |
| silene | f8v f11r | 1 |
| thistle | f40v f41r f54r | 2 (f40v f41r adjacent, dropped) |
| primula | f39v f40r | 0 (adjacent, group drops out) |
| boragine | f30v f46v f56r | 3 |
| tamus | f17v f49r | 1 |
| herba paris | f5r f15v | 1 |
| crassulatea | f3r f13v | 1 |
| arum | f27r f28r f42r | 2 (f27r f28r adjacent, dropped) |
| artichoke | f40v f50r | 1 |

9 groups, 14 pairs. All 23 group pages are eligible in both readings. f40v is in two groups and is drawn separately in each.

## Statistic and null

Statistic: the mean over kept pairs of (shared tokens) over (the shorter page's tokens), where shared tokens are the sum over words of the smaller count in the two pages.

Null: 10,000 draws, `random.Random(782)` per reading. Each draw resamples every group whole. Control pages come only from herbal pages that are in no group, in the same A/B as the page they replace. Pages in a group are drawn in herbal order. A candidate must be at least 4 herbal pages from the earlier chosen pages that have a kept pair with it, and its spacing must be within 30% of the real pair's spacing. All pages in a drawn group are distinct. A group draw restarts if a page has no candidate. p = (1 + draws at or above observed) / (1 + draws).

## Gate

Committed before the full score. For each reading the null above is fixed (it does not depend on plants).

- Plant: for each kept pair, x% of the later page's words (rounded) are replaced by draws with replacement from its partner. Seeds are strings `782-plant-{x}-{i}`, copy i of 20.
- Detection: p at or below the reading's alpha (ZL3b .0125, IT2a .05).
- Gate a: detection at 3% in 16 of 20 copies. Sizes 1, 2, 4, 5% are reported for size.
- Gate b: 20 random pair sets (null-style draws, seeds `782-false-{i}`) called in at most 2 of 20.
- Either gate failing makes the reading untestable.
- The gate phase does not compute the observed statistic.

Calls: supported when ZL p is at most .0125 and IT2a p is at most .05, both readings testable. Refuted when both pass the gate and neither call holds. Otherwise undecided (or untestable when ZL fails its gate).

## Fixture

`scripts/t782_run.sh fixture` passes. It checks the loader on a hand file, the pair filter, the shared share against a hand count, control constraints (group exclusion, language, spacing, distinct pages), plant size, p values and gate behavior. Seven mutations fail it: lowgate, adjacent, groupctl, nolang, wide, longer, sloppyp.

## Gate results

| Reading | 1% | 2% | 3% (need 16) | 4% | 5% | Random sets called (limit 2) | Result |
|---|---:|---:|---:|---:|---:|---:|---|
| ZL3b | 16 | 20 | 20 | 20 | 20 | 1 | testable |
| IT2a | 20 | 20 | 20 | 20 | 20 | 4 | untestable (gate b) |

IT2a fails gate b by the rule as filed. A post hoc `fa` phase (400 random sets, run after the gate) calls 14 of 400 at alpha .05 in IT2a (3.5%) and 5 of 400 at alpha .0125 in ZL3b (1.25%). That suggests 4 of 20 was a high draw, not a miscalibrated test. The rule is not changed. IT2a is scored and reported but its call does not count as testable.

## Beside (labeled post hoc, after the gate commit)

Per-pair and per-group values, a leave-one-group-out column, the dropped adjacent pairs' values, and a variant with the 30 commonest herbal words removed. None has a gate. The plant-ID notes' wrong IDs would dilute any of these.
