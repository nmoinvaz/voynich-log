# T1690: does a page that writes longer e runs also write longer i runs?

**Verdict: refuted.** In `IT2a`, the page scores of the `e` runs and the `i` runs correlate at r = .301
over 47 pages. p = .0578, above the .05 bar.

**Read it narrowly.** It is close to the bar. It rules out one habit that sets both run classes and
nothing else. It does not show that the two leans are unrelated: a shared part beside separate leans
of each class fits this result.

![Page scores of the two run classes, and r against its permutation null](score.svg)

## Deciding values (`IT2a`)

| Value | Result | Bar | Met |
|---|---:|---|---|
| Forecast: planted copies with p below .01 | 1000 of 1000 | at least 970 | yes |
| Positive control: planted copies with p below .01 | 20 of 20 | at least 18 | yes |
| p of r (one-sided) | .0578 (577 of 10,000) | < .01 supported, > .05 refuted | refuted |

The permutation error of that p is about .002.

| r | Value |
|---|---:|
| Manuscript | .301 |
| Permutations: mean, 95th percentile, 99th, largest | .112, .311, .388, .541 |
| Forecast copies: lowest, median, highest | .487, .708, .863 |
| Positive control copies: lowest, median, highest | .546, .718, .796 |
| Unplanted null arm: lowest, median, highest | -.319, .049, .287 |

The permutations hold each page's language and section, so their mean is not zero. What they keep
(section mean leans, and two pages alone in their group) gives r of about .11.

The manuscript's r is below every one of the 1000 copies that had only a shared lean of SD .6.

## What the rule's "refuted" can miss

| Planted world | p below .01 (`IT2a`) | p at or below .05 (`IT2a`) | median r |
|---|---:|---:|---:|
| Shared lean only | 1000 of 1000 | 1000 of 1000 | .708 |
| Shared lean plus a separate lean per class, each SD .6 (not deciding) | 125 of 200 | 166 of 200 | .391 |
| No lean (null arm) | 0 of 20 | 0 of 20 | .049 |

With separate leans as large as the shared one, 34 of 200 copies ended above .05. A smaller shared
part would be missed more often.

## Not deciding

| Group | `IT2a` pages | `IT2a` r | `IT2a` p | `GC2a` pages | `GC2a` r | `GC2a` p |
|---|---:|---:|---:|---:|---:|---:|
| all | 47 | .301 | .058 | 50 | .249 | .095 |
| Currier B | 46 | .301 | .058 | 48 | .244 | .095 |
| Currier A | 1 | | | 2 | | |

Currier A has too few pages for a correlation. The result is about Currier B.

| Pages whose two scores have one sign | `IT2a` | `GC2a` |
|---|---:|---:|
| Manuscript | 34 of 47 (72%) | 33 of 50 (66%) |
| Permutation mean | 56% | 54% |
| One-sided p | .0125 | .044 |

The signs agree more often than under the permutations, at a level short of .01.

`GC2a` (exploratory) passed both gates (999 of 1000 and 20 of 20; null arm 0 of 20). Under the same
rule it would also read refuted.

## Limits

* Runs are counted by eye. A transcriber or a faded page could move both classes together.
* Only Currier language and section are held. Hand, quire, layout and neighboring words are not.
* A page enters only with `V` of 2 or more in both classes. That leaves 47 pages, nearly all of
  Currier B.

## Where the task or the plan needed a choice

* The issue says a token with both an `e`-run and an `i`-run twin counts in one class only. No word is
  in a twin of both classes, so no token was affected (`in_both_classes` in `cells_*.json`).
* "Permutations of page labels" was read as moving page scores among pages of one language and
  section. A token-level reading was not run.
* "A shared planted lean of SD .6" was read as a normal draw per page, as T1680 did.
* The both arm was added by the plan.
* The issue asks for the correlation by Currier language. Only B could be computed.
* The branch is based on `runs/i1282-t1679`, not `origin/main`, on the coordinator's instruction. The
  cells are T1679's, not T1687's.

The page z of every entered cell equals T1679's committed value to 1e-12.

## Commands

From the repository root. `DL` is `~/Source/voynich-log/dl`, `<scratch>` an empty folder. Python 3.14,
`nice -n 10` and at most 2 processes for the phases.

| Command | Commit holding its output | Exit |
|---|---|---:|
| `python3.14 -B -s scripts/t1690.py check` (self-test) | | 0 |
| `bash scripts/t1690_phase.sh cells DL` | fd5a2489 | 0, 0 |
| `bash scripts/t1690_phase.sh forecast DL` | 543bc588 | 0, 0 |
| `bash scripts/t1690_phase.sh control DL` | 569c377e | 0, 0 |
| `bash scripts/t1690_phase.sh score DL` | 38d15102 | 0, 0 |
| `bash scripts/t1690_repeat.sh DL <scratch>` | this one | 0 |
| `python3.14 -B -s scripts/t1690_graph.py` | this one | 0 |

The repeat made all 12 JSON files of the four phases again under each of `PYTHONHASHSEED` 0 to 4: 40
runs, all exit 0, all byte-identical to the committed files. No value has a spread over hash seeds.
`score.svg` was made twice with the same bytes.

## Files

* `plan.md`: the rule, committed and pushed before any value it judges.
* `cells_*.json`: tokens and `V` per page and class.
* `forecast_*.json`, `control_*.json`, `null_arm_*.json`, `both_arm_*.json`: the gates and arms.
* `score_*.json`: r, p, languages, sign agreement, the null histogram and each page's two scores.
* `score.svg`: the graph.
