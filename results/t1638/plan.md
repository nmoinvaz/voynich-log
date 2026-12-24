# T1638 plan: the first-line drift, pooled over three pairs

Issue #1241. A new test. IT2a decides. ZL3b is exploratory. No decoding: positions of words are measured.

Written and pushed before any value it judges. "Choice" marks a step the issue's rule leaves open.

## What has been seen

- T1623 (#1226): its plan, README, script, twin lists and control. The control is on shuffled copies only.
  No first-line or other-line value of the manuscript was computed.
- The T1600 and T1607 work listed in T1623's plan: whole-file and Currier or hand values, not by first line.
- The base branch is `runs/i1226-t1623` (9df0389e), as the task says, not `origin/main` as the issue says.

## Reused from T1623, unchanged

`scripts/t1638_run.py` imports `scripts/t1623_run.py`. T1623's [plan](../t1623/plan.md) defines:

- the inputs and their SHA-256, checked on load: `dl/ivtff/IT2a-n.txt` and `ZL3b-n.txt`;
- the loader, paragraph lines, first lines, the paragraph unit, words and glyphs;
- rightwardness, the three twin pairs (`ch`/`sh`, `o`/`qo`, `t`/`k`) and D for a group of lines;
- the committed twin lists in `results/t1623/pairs.json`, rechecked against the loader on every use;
- the within-line shuffle and the plant: a family word swaps rightward with a word outside its family.

## Statistic

- Per pair: diff = D over first lines minus D over other lines.
- Pooled = sum of w x diff / sum of w over the three pairs.
- Choice: "token-weighted" means w = the pair's mid-line tokens counted in D, first and other lines together.
- Choice: D, diff and w are all recomputed in every resample.
- This is the issue's statistic. T1623's recommended task spoke of one D over all 65 twin pairs, which differs.
- Interval: 1,000 resamples of paragraphs, `random.Random(1638)`, the same draws for every interval of a
  file, all three pairs sharing a draw. Choice, as T1623: 95% percentile interval, 25th smallest to 25th
  largest. A resample where any pair has no first-line or other-line D is left out and counted.

## Power gate, scored first

- Choice: one planted copy carries all three pairs, since one copy gives one pooled interval. Lines are
  shuffled once, then ch, o and t are planted in that order, in first lines only.
- Choice: a plant moves words of the other families, so the three probabilities are set together. Each
  starts at T1623's value and is stepped until every pair's mean D over 200 calibration copies is within
  .0005 of +.04, at most 40 steps. The last step is used and its mean D reported.
- 20 copies, seeds `1638:positive:<i>`; calibration seeds `1638:cal-first:<i>`.
- **Bar: the interval lies above 0 in at least 18 of 20.** Choice: "excludes 0" counts only the planted
  sign. Intervals below 0 are reported.
- Below 18: `control-failed`. No observed value is computed and the negative controls are not run.
- Not deciding: T1623's own 20 positive copies per pair, remade exactly and pooled. It shows whether the
  joint plant changes the answer. It cannot pass or fail the gate.

## Negative controls (choice: the task asks for them, the issue names none)

Run only if the power gate passes. 20 copies each. **Bar: at most 3 of 20 intervals exclude 0, in each.**

- Unplanted: shuffled only, seeds `1638:unplanted:<i>`.
- Same drift: +.04 in first lines and in other lines, the other-line probabilities set as above
  (`1638:cal-other:<i>`), seeds `1638:same-drift:<i>`.

A missed bar makes the verdict `control-failed`, with no observed value.

## Verdict, IT2a

| Interval | Verdict |
|---|---|
| excludes 0, either sign | supported |
| includes 0 and lies within -.03 to +.03 | refuted |
| includes 0 and reaches past either bound | mixed |

Abstain: `control-failed` as above. `undecided` if a pair had fewer than 5 twin pairs, which the committed
lists rule out (18, 23, 24), so the script has no such branch.

## Expected power, from T1623's control only

- T1623's mean half-widths were .044, .043 and .042. If the pairs' errors were independent, the pooled
  half-width would be near .025.
- A +.04 difference would then be found about 88% of the time, and 18 or more of 20 about half the time.
  The gate is near a coin flip. The bar is the issue's and is not changed.
- At that width an interval fits within plus or minus .03 only if the value is within about .005 of 0.
  `refuted` is therefore hard to reach.

## Reported, not deciding

- Each pair's D first, D other, difference, twins and tokens.
- ZL3b: the pooled value and interval with its own twin lists. It has no control of its own.
- Currier A and B (`$L`): the pooled value, both files.

## Runs

Python 3.10, standard library, one process at below-normal priority.

1. `check`
2. `power <dl>`, committed
3. `negative <dl>`, committed, only if the gate passed
4. `score <dl>`
5. `scripts/t1638_repeat.sh <dl> <scratch> 4` remakes the outputs under `PYTHONHASHSEED=4` and compares
   them byte for byte. No value depends on set order, so one other seed is run.
