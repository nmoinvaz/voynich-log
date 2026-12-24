# T1720: recount of T691 item 5 (a line's opening glyph carries no key to its line)

**Verdict: supported.** All 38 deciding values match, the gate outcomes follow and the call is shared in both readings. This holds under the reviewed code's conventions, not from the reports alone.

## Deciding values

| Reading, hand | Lines | Lines used | Observed z | Plants found of 20 | Gate | Key (z >= 3) |
|---|---|---|---|---|---|---|
| ZL3b 1 | 1477 / 1477 | 811 / 811 | -0.23 / -0.23 | 20 / 20 | testable | none |
| ZL3b 2 | 1227 / 1227 | 916 / 916 | 2.09 / 2.09 | 18 / 18 | testable | none |
| ZL3b 3 | 1180 / 1180 | 797 / 797 | -1.35 / -1.35 | 17 / 17 | testable | none |
| IT2a 1 | 1477 / 1477 | 804 / 804 | -0.85 / -0.85 | 19 / 19 | testable | none |
| IT2a 2 | 1228 / 1228 | 914 / 914 | 1.16 / 1.16 | 16 / 16 | testable | none |
| IT2a 3 | 1179 / 1179 | 788 / 788 | -1.24 / -1.24 | 18 / 18 | testable | none |

Each cell is target / mine. Call: shared / shared in ZL3b and in IT2a. Tolerances are in checks.csv. All 50 values beside (false positives, planted z ranges, hand 5 and A-minus-hand-1 counts, pooled z) pass too.

## How much this shows

- The exact agreement comes from taking the code's random seeds. It shows the report follows from the stated steps, not that another draw would give it.
- With my own seeds (checks.csv, "own seeds") plants found are 19, 17, 19, 20, 16, 18 and mean z over 20 seeds is -0.21, 2.21, -1.39, -0.83, 1.12, -1.24. All gates and calls hold.
- IT2a hand 2 sits at the gate bar (16 of 20) in both. Another draw could make it untestable. The call would stay shared on hands 1 and 3.
- The committed loader keeps letters inside braces and reproduces the logged values, so no older loader was needed.

## Blind pass

blind.csv, built from the reports alone, failed: ZL3b hands 2 and 3 missed the gate, so its ZL3b call was untestable. Causes, in unstated.csv:

- The key statistic. The reviewed code takes one mutual information over all glyphs of words 3-5. I took one per word and combined them. This drives the z and plant differences.
- Lines. The code drops pages with no $L (f65v, hand 3) and lines with no plain a-z word (one on f84v), and drops words with other characters.

## Commands

| Command | Exit |
|---|---|
| `PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1720_blind.py > blind.log` | 0 |
| `PYTHONHASHSEED=0 nice -n 10 python3.14 -B -s scripts/t1720_judged.py > judged.log` | 0 |
| `python3.14 -B -s scripts/t1720_checks.py` | 0 |
| `PYTHONHASHSEED=1 nice -n 10 python3.14 -B -s scripts/t1720_judged.py > judged2.log` | 0 |
| `cmp judged.log judged2.log` | 0 |

My code takes no order from a set, so two hash seeds were run rather than five.

## Exposure

- Before the blind counts: the reports and plans under results/t691 and results/t678, the T691 and T678 task rows, the issue, and findings.csv rows F779, F808 and F809. File names of the JSON and logs were listed, not opened.
- After the blind push: scripts t691_hands.py, t691_report.py, t326_opening_key.py, t325_oddity_screen.py, t414_load.py, and parts of t389_panel.py, t328_gap_junction.py, t130_133.py, anomaly_map.py, t668_hands.py, t385_common.py and related imports.
- No t691 or t678 JSON output or log was opened.

## Slips in the target's files

1. F808 says hand 5 and the other A pages have 70-71 lines of 6+ words. t691.md gives 69 for A-minus-hand-1 in IT2a.
2. F808 says hands 2 and 3 are Currier B. Hand 3 also has 80 A lines, as T691's plan.md says.
3. plan.md says file sha256s are listed in REPORT.md. results/t691 has no such file.
4. plan.md says each eligible line takes the planted swap. The code gives it to every line after a paragraph's first, of any length. Only lines of 6+ words enter the statistic, so the effect is on which glyphs rank 2nd and 3rd.
5. Neither plan.md nor t691.md states the key statistic; it is only in T326's script.
