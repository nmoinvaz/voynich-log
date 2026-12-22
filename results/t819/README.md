# T819: do fixed-size plant gates overstate the power behind four refutations?

Methods audit. The four producer gates were rerun with the planted count drawn per draw from a binomial. No manuscript statistic was scored beyond what each gate computes. findings.csv is unchanged. Plan: [plan.md](plan.md), written before any run.

**Result.** One of the four is flagged. F757 (T661) falls under its bar in all three readings. F732, F763 and F857 still meet their bars.

## Rule (fixed in plan.md)

Seed `Random(819)`. The producer's gate function runs unedited. Only the planted count changes, drawn from a binomial whose mean is the original plant. The original number of draws (20) and the original bar stay. Backed if the binomial run meets the bar in every reading, else flag.

## Result per finding and reading

Detections out of 20 draws. Source: `t819.csv`.

| Finding | Reading | Original fixed | Fixed, seed 819 | Binomial | Bar | Met | Weak control (30% of plant) |
|---|---|---:|---:|---:|---|---|---:|
| F732 T653 | ZL3b, opening-only plant | 20 | 20 | 20 | 20/20 | yes | 0 |
| F732 T653 | ZL3b, all-position (no effect) | 20 | 20 | 20 | at least 18/20 | yes | 20 |
| F757 T661 | ZL3b | 20 | 20 | 10 | at least 18/20 | **no** | 8 |
| F757 T661 | IT2a | 20 | 20 | 13 | at least 18/20 | **no** | 4 |
| F757 T661 | GC2a | 20 | 20 | 5 | at least 18/20 | **no** | 9 |
| F763 T679 | ZL3b | 20 | 20 | 20 | at least 18/20 | yes | 0 |
| F763 T679 | IT2a | 20 | 20 | 20 | at least 18/20 | yes | 0 |
| F763 T679 | GC2a | 20 | 20 | 20 | at least 18/20 | yes | 0 |
| F857 T765 | ZL3b A | 20 | 15 | 18 | at least 16/20 | yes | 2 |
| F857 T765 | ZL3b B | 19 | 19 | 19 | at least 16/20 | yes | 5 |
| F857 T765 | IT2a A (beside, no bar) | 19 | 19 | 19 | none | n/a | 6 |
| F857 T765 | IT2a B (beside, no bar) | 19 | 19 | 16 | none | n/a | 4 |

Unplanted false alarms in the binomial runs: T661 0 of 20 in each reading (bar at most 1), T679 0 of 20 (bar at most 1), T765 0 to 2 of 20 (reported by the producer, no bar).

## Exploratory: per-draw rates from 200 draws

Not in the rule. Ten runs of 20 draws each (seeds 819 and 8191 to 8199), for the binomial plant and for the fixed plant. A 20-draw gate is a coarse read of these rates.

| Finding | Reading | Binomial, 200 draws | Fixed, 200 draws | Binomial, goal capped at ceiling |
|---|---|---:|---:|---:|
| F732 | ZL3b opening | 199 (99.5%); exact 99.85% | 200 | n/a |
| F757 | ZL3b | 117 (58.5%) | 200 | 190 (95.0%) |
| F757 | IT2a | 93 (46.5%) | 200 | 189 (94.5%) |
| F757 | GC2a | 88 (44.0%) | 200 | 182 (91.0%) |
| F763 | ZL3b, IT2a, GC2a | 200 each | 200 each | n/a |
| F857 | ZL3b A | 173 (86.5%) | 174 | n/a |
| F857 | ZL3b B | 183 (91.5%) | 191 | n/a |
| F857 | IT2a A | 180 (90.0%) | 180 | n/a |
| F857 | IT2a B | 168 (84.0%) | 191 | n/a |

## What each result says

* **F732.** The plant is 5% of 3,939 eligible openings (197). Binomial SD is 13.7. The bar needs 158 or more, 2.9 SDs below the mean. Per-draw detection is 99.85%, so 20 of 20 happens about 97% of the time. The fixed plant adds little.
* **F757.** Flagged, and mostly because of the plant's reach. The fixed target (mean + 26 triples: 128, 126, 124) sits 3, 1 and 0 under the largest total the pair-preserving orders allow (131, 127, 124). A binomial goal (SD about 11) lands above that ceiling 30 to 70% of the time. The plan counts such a draw as a miss, as T743 did, so detection falls to 44 to 58.5%. If a goal above the ceiling is planted at the ceiling (exploratory), detection is 91 to 95%, near the 18-of-20 bar's implied 90%. The fixed gate's 20 of 20 therefore rests on a target at the ceiling.
* **F763.** The plant is 60% of the later edges (374 of 624 in ZL3b). The binomial SD is about 12. The classifier calls formula on every plant in every reading. No change.
* **F857.** The plant is a +.05 correlation by upward swaps. Original plants use a mean of 40.5 (A) and 56.0 (B) accepted swaps in ZL3b, 39.7 and 55.0 in IT2a. A binomial count of that mean has an SD of 13 to 16% of the swaps. Detection needs +.029, so the null copy's own spread decides the outcome and the swap count barely matters: 86.5 and 91.5% binomial against 87 and 95.5% fixed in ZL3b. The normal approximation in T803's lead (about 88%) agrees. The gate is marginal in both forms. With seed 819 and a fixed plant, ZL3b A scores 15 of 20 and would miss the 16-of-20 bar. At 86.5% per draw, the chance of 16 or more in 20 is 88% for A and 98% for B.

## Controls (kept)

| Control | Result |
|---|---|
| Wrapper in fixed mode with the producer's seed reproduces the logged gate | T653 controls table, T661 three control rows, T679 all 60 control-trial rows and call counts, T765 both `gate_*.json` files: identical |
| T765's reimplemented swap loop equals `Test.plant` on the same stream | equal in all four sections |
| Weak plant (mean at 30% of the original) must fail the bar | fails in every gated unit: T653 0/20, T661 8, 4, 9, T679 0, 0, 0, T765 2, 5, 6, 4 |
| Timing | one full gate takes 3 s (T653), 35 s (T765), 49 s (T661) and 69 s (T679); nothing near 20 minutes |

## What limits the reading

* A binomial plant is defined here for each producer's own plant unit. T765's unit is a swap count, since its plant is a correlation goal. Another unit (a random effect size) would give another spread. T803's normal approximation is that case, and it lands at the same rate.
* T653's all-position control is a no-effect check. Its 20 of 20 is not a power figure.
* T679's single 20% plant is not gated by the producer and was left as it was.
* 20 draws give a coarse bar test. F732 and F857 are decided by chance at the edge in some seeds. The 200-draw rates are exploratory.
* F757's flag says the gate's 20 of 20 does not carry over to a plant of that expected size. It does not say the plant is undetectable: with the ceiling honored, per-draw detection is 91 to 95%.
* For T661, plan.md fixed the miss convention for a goal above the ceiling. The cap variant was added after seeing the misses and is exploratory.

## Files

| File | Content |
|---|---|
| plan.md | question, rule, controls, committed before any run |
| t819.csv | one row per finding and reading: logged, fixed rerun, fixed seed 819, binomial, weak, bar, 200-draw rates |
| runs/*.json, runs/*.log | every run, with the drawn counts; `exits.txt` holds exit codes; `jobs*.txt` list the exploratory seeds |
| runs/time_fixed.txt | wall time of one full gate |

Scripts: `scripts/t819_gate.py` (wrapper), `t819_run.sh` (run pattern), `t819_report.py` (CSV).

Seeds: wrapper stream Random(819); exploratory repeats 8191 to 8199; T679's separate single-plant stream Random(8190). Fixed mode keeps each producer's own seed (653, 2661, 1679 and 2679, 765).

Reproduce one run from the research archive:

```sh
cd ~/v/vr && nice -n 10 uv run -q --offline --python 3.13 --with numpy python -I -B -u \
  ~/w422/scripts/t819_gate.py . ~/w422/dl/bible ~/w422/scripts ~/w422/dl OUT t661 binomial
```
