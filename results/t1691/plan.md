# T1691 plan: are neighboring paragraphs' twin leans more alike than distant ones?

Issue #1294. A new test, not a recount. T1678 found that the paragraphs of one page lean differently.
That holds for a state set afresh at each paragraph and for a state drifting down the page. A drift
makes neighbors more alike than paragraphs further apart; a reset does not. No decoding: word forms
and their places are counted.

Written and pushed before any value it judges. "Choice" marks a step the issue leaves open.

## What has been seen

* T1678's plan, report and group values. Its `score_*.json` files hold z per paragraph and pair. They
  were not opened, and no paragraph score has been set beside its neighbor's.
* T1671's plan and code. T1663's page result. T1659's closing summary.
* `scripts/t1691.py` has run only its self-test, on made-up data.

## Data and code

| File | Role | SHA-256 |
|---|---|---|
| `dl/ivtff/IT2a-n.txt` | decides | `7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5` |
| `dl/ivtff/GC2a-n.txt` | exploratory | `b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f` |
| `results/t1607/pairs.json` | twin lists | `8ec2d1bbddac7bff2ba4aa80d90934f56f368eb202c8717d018e8582e0c01a5b` |
| `results/t1678/cells_IT2a.json` | cells | `fd5dc8f4fe8c2d135b484cd0eaeb6131e0bdda3c06b534eb962247a38dbc5c05` |
| `results/t1678/cells_GC2a.json` | cells | `cf5b331d620230d275317a05f2724cc036ca47e444b81a6794af15e2e3920390` |
| `scripts/t1691.py` | this test | `2659cd1b56938e2ff4a4509ffe2ce998dff24f7d1bd48cc96ecf9ef3a214d422` |
| `scripts/t1678.py` | cell floor | `5b1e0938d7746074c3b2d0e34f1cdae48e82d83c7eb88811ed916d5aa5032d15` |
| `scripts/t1671.py` | paragraphs, strata | `41826da362bdc7943335944f062c281fbc012782da8200cae84f7ac4720db0c9` |
| `scripts/t1663.py` | cells, redeal | `ceb4fcae58b4780503fe58564fdcc441f689fdd8658edc52a8c62537d2ddb137` |

`t1600.py`, `t442_ivtff.py`, `t442_load.py` and `t442b_tables.json` are as in T1678's plan.

## Units

* Tokens, twin pairs (`ch`/`sh`, `o`/`qo`, `t`/`k`), paragraphs (`<%>` to `<$>`), strata (language x
  pair x twin x fifth of the line x page) and cells (paragraph x pair, `V` at least .5) are T1678's.
  The script stops unless its cells equal T1678's committed ones.
* **Paragraph score:** `-sum(O - E) / sqrt(sum V)` over the paragraph's cells. Choice: the cells are
  T1678's, so a pair with `V` under .5 in a paragraph adds nothing.
* **Orientation:** T1607's A forms (`ch`, `o`, `t`) sit further right in the line, so the drift's
  left forms are `sh`, `qo` and `k`. The minus sign counts those. All three pairs turn the same way,
  so the sign does not change any product. It only sets the sign of the first-paragraph report.
* **Scored paragraphs:** summed `V` at least 1. **Scored pages:** at least 3 of them.
* **Distance** (choice): the difference of the paragraphs' numbers on the page, in file order, counting
  unscored paragraphs. Neighbors differ by 1, distant pairs by 2 or more.
* `cells_<file>.json` holds each scored paragraph's token count, `V` and pairs, and both lists of
  paragraph pairs. It holds no `O`, `E` or score.

## Statistic and null

* Mean of `s_a x s_b` over all neighbor pairs, minus the same mean over all distant pairs. Choice:
  pooled over pages, each pair counting once.
* Null: 10,000 shuffles of the scores among each page's scored paragraphs, `random.Random(1691)`. The
  places stay, so both pair lists stay. Every copy and the manuscript get the same shuffles.
* One-sided p = (1 + shuffles at or above the observed) / 10,001. The sum over all pairs of a page does
  not change with order, so the comparison is made on the neighbor sum, with a 1e-9 slack.

## Planted copies

* Each paragraph of a page, scored or not, gets a log-odds `x`. `x = .7 x (the one above) + noise`,
  noise normal with SD .6. Choice: .6 is the SD of the noise, not of `x`. The first paragraph of a
  page is drawn from the chain's resting spread, SD .6 / sqrt(1 - .49) = .840.
* The same `x` serves all three pairs. Within a stratum the A labels are redealt, with each token's
  odds of A multiplied by `exp(x)` and the stratum's `N` and `K` kept, so each page keeps its own
  lean. The redeal is drawn exactly, not by rejection.

## Gates and arms, in order

1. **Forecast**, from counts alone: 1,000 planted copies, `random.Random(16911)` (choice). At least
   970 must give p below .01. Else **control-failed**, and nothing more runs for that file.
2. **Positive control**: 20 planted copies, `random.Random(16912)` (choice). At least 18 must give p
   below .01. Else **control-failed**, and the manuscript is not scored.
3. **Unplanted null arm**, not deciding: 20 copies redealt with no plant, `random.Random(16913)`
   (choice). The counts below .01 and above .05 are reported beside the control.

`GC2a` runs the same gates. A `GC2a` gate failure drops only `GC2a`. An `IT2a` failure stops both.

## Decision, from `IT2a` only

1. **control-failed**: an `IT2a` gate missed.
2. **undecided** (choice): no scored page, no neighbor pair or no distant pair.
3. **supported** (the state drifts down the page): p below .01.
4. **refuted** (reset at each paragraph, no order): p above .05.
5. **mixed**: otherwise.

A bug, a hash mismatch or a difference between two runs stops the task. No bar changes after a value
is seen.

## Reported, not deciding

* The statistic and p in the pages of each Currier language, with shuffles seeded the same way.
* The first paragraph's score less the mean score of the page's scored paragraphs, averaged over the
  scored pages whose paragraph 1 is scored, with a two-sided p from the same shuffles (choice).
* `GC2a`, the whole score.

## What the statistic cannot tell apart

* A drift from any habit that depends on a paragraph's place on the page, such as a special first
  paragraph. The shuffles move paragraphs across the whole page.
* A drifting state from a drifting subject whose vocabulary acts through neighbor words.
* A reset from a drift weaker than the planted one. A refuted result rules out the planted size only.
* Longer paragraphs have finer scores. The shuffles move scores between paragraphs of unequal `V`.
* The forecast and the positive control share one plant model.

## Commands

Python 3.10, standard library, `nice -n 10`, one process. Windows 11, Git Bash. The worktree was made
with `git -c core.autocrlf=false worktree add`, from `runs/i1281-t1678`.

```
python -B -s scripts/t1691.py check
bash scripts/t1691_phase.sh cells    <dl>
bash scripts/t1691_phase.sh forecast <dl>
bash scripts/t1691_phase.sh control  <dl>
bash scripts/t1691_phase.sh score    <dl>
bash scripts/t1691_repeat.sh <dl> <scratch>
```

The first run uses `PYTHONHASHSEED=0`, the repeat `PYTHONHASHSEED=1`, compared with `cmp`. Choice: no
value depends on set order, so seeds 0 to 4 are not all run.
