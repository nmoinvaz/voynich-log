# T810: do the untagged ZL panels read like A, B, or neither?

Verdict: **control-failed. No panel was scored**, not even descriptively (coordinator's rule: a failed control means the manuscript is not scored). The question stays open.

Issue #413, branch runs/i413-t810, seed 810, plan frozen before the gate (`plan.md`, `plan.sha256`). Raw: `gate_READING_VARIANT.json` (six files), `score.json` (verdict only), `tables.md`, `t810.svg`, `logs/`.

## What the gate shows

| Gate | Result | Needed |
|---|---|---|
| Held-out A and B draws called right, 6 runs, 19 to 28 sizes each | A 87-94%, B 88-93% (means 90-91%); ceiling about 95% | 80% |
| Latin control, Vulgate and Pliny placed (held-out poured pages) | Vulgate 88-97% by size (means 91-94%), Pliny means 95% | 80% |
| Mix plant 30%, 16 of 20 draws past the pure side's bar | 0 sizes pass in every run (B + A words 3-17 of 20 per size, A + B words 0-20; no size reaches 16 in both directions) | 16 of 20 |
| Apicius outside both, pooled over sizes | ZL3b base 83.5% (passes); ZL3b merge 72%, ZL3b trim 56%, IT2a base 57%, IT2a merge 67%, IT2a trim 53% | 80% |

The test separates held-out A pages from B pages and places Latin Vulgate and Pliny. It cannot see a 30% mix of the other register, and its "outside both" call does not hold for Apicius in five of six runs.

## Mix detection by fraction and size (ZL3b base, share of 200 draws past the pure side's bar)

| Words | Direction | 10% | 20% | 30% | 50% | 70% | 90% |
|---:|---|---:|---:|---:|---:|---:|---:|
| 45 | B + A words | 0.14 | 0.22 | 0.51 | 0.87 | 0.99 | 1.00 |
| 45 | A + B words | 0.07 | 0.07 | 0.17 | 0.38 | 0.74 | 0.98 |
| 96 | B + A words | 0.10 | 0.28 | 0.49 | 0.98 | 1.00 | 1.00 |
| 96 | A + B words | 0.09 | 0.10 | 0.17 | 0.31 | 0.71 | 0.99 |
| 245 | B + A words | 0.17 | 0.39 | 0.69 | 1.00 | 1.00 | 1.00 |
| 245 | A + B words | 0.33 | 0.45 | 0.60 | 0.95 | 1.00 | 1.00 |

A mix is seen at 80% once half the words come from the other side (B + A words at all sizes; A + B words only at 245 words). Mixed draws are asymmetric: A text with B words needs 90% replaced at 45 and 96 words.

## Apicius as the outside control

Apicius was the coordinator's substitute for the Psalter, and it was a poor outside control here. It is Latin cookery and shares food words with Pliny, so its cross-entropy under the B model often does not pass the bar. Its placement also moves with the reading and variant (53-84% pooled) and with size (43-98%), and the pilot on seed 811 gave 48-70% on the same layouts, so one pour start moves it more than the 80% line. A pass at ZL3b base comes from the larger sizes. A cleaner outside text (a non-food Latin work, or a language the models never saw) would test "outside both" better.

## Notes

* Seed 810 gate draws and the Latin pour starts differ from the seed-811 pilot, which I saw before the plan was frozen (`plan.md` fill 11).
* The reference counts are A 114, B 82 (the issue says 81). The untagged panels with 40 or more words in C, R and P lines: ZL3b 27, IT2a 27 (I had counted 26 before bracket words were resolved).
* Labels pooled by quire group were not scored.
* Rule decisions made while writing are listed in `plan.md` (fills 1-9); the coordinator accepted them.

## Reproduce

```
nice -n 10 uv run -q --python python3.14 --with numpy python -I -B scripts/t810_register.py IVTFF_DIR dl results/t810 gate ZL3b base   # each of 2 readings x base, trim, merge
nice -n 10 uv run -q --python python3.14 --with numpy python -I -B scripts/t810_register.py IVTFF_DIR dl results/t810 score
nice -n 10 uv run -q --python python3.14 python -I -B scripts/t810_report.py
```
