# T1063: replay of T458

**Verdict: supported.** T458 reproduces. Every output value equals T458's, and every decisive number
in F741 and `t458.md` comes out the same. Full replay, no subset, no script changed or patched.

Decisive numbers were named in `plan.md` before the run: the S0 calibration, the signature counts and
checks, controls C1-C6, and the P scores of the generator seeds and of Voynich A and B.

## Byte differences

Five of nine files are byte-identical. The other four differ only in order:

- `measures.json`, `classifier_selfcite.json` and `classifier_voynich.json` hold the same values with
  keys in another order. The dicts are filled from `pool.imap_unordered`
  (`scripts/t458_classifier.py`).
- `t458.svg` follows that order when it gives each dot its vertical jitter. All 407 dots keep their
  horizontal position and color, and the rest of the file is identical.

## Two prose numbers that do not match, in T458's own files too

Neither is a replay difference or a decisive number.

| Where | Says | Data gives | Cause |
|---|---|---|---|
| `results/t458/t458.md:85` | .063 bits net for A in pieces | .062 (`results/t458/signatures.json:6-7`: .585577 - .523087 = .062490) | the rounded terms were subtracted, .586 - .523 |
| `results/t458/plan.md:32` | median gibberish length about 280 | 270.5 raw words, 268.5 after cleaning | a loose premise |

The other length premises are raw word counts: longest 482 (`t458.md:10`, F741) and 31 samples of 200
words or more (`plan.md:62`). The scripts train on cleaned text, where the longest is 480 and 30 samples
reach 200. No verdict depends on it: no sample reaches 1,000 words on either basis.

## Commands

`scripts/t1063_run.sh DL` ran each step as `nice -n 10 uv run -q --no-project --python 3.14
--with numpy==2.5.5 --with scikit-learn==1.10.0 --with scipy==1.18.1 python -I -B`, at most 2 workers,
one thread each.

```
selfcite exit 0 6 s: scripts/t458_selfcite.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK DL results/t1063/replay
signatures exit 0 4 s: scripts/t458_signatures.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK DL results/t1063/replay
classifier_measure exit 0 131 s: scripts/t458_classifier.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK DL results/t1063/replay measure
classifier_controls exit 0 88 s: scripts/t458_classifier.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK DL results/t1063/replay controls
classifier_selfcite exit 0 45 s: scripts/t458_classifier.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK DL results/t1063/replay selfcite
classifier_voynich exit 0 28 s: scripts/t458_classifier.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible WORK DL results/t1063/replay voynich
report exit 0 0 s: scripts/t458_report.py results/t1063/replay
```

The comparison, exit 0:

```
uv run -q --no-project --python 3.14 --with numpy==2.5.5 python -I -B scripts/t1063_compare.py DL
```

`DL` holds the three public repositories at the commits in `results/t458/sources.md`, cloned because
they are not in `dl/` on this machine. The 12 script inputs with a recorded sha256 match it.

## Not compared

- Values `t458.md` quotes from Parisel's paper: 37,000 words, pieces of 1,000 and 2,000, the slot
  generator's .169 and the published .230 less .049 for A.
- The 4 recorded sha256 of the two papers, which no script reads.
- The ten `selfcite_seed*.lines.jsonl` have no T458 copy. Seed 19 passes the archive port check, and
  everything computed from the ten texts is equal.

T458 recorded no library versions. The pinned ones give the same forest scores.


## Output files

| File | Bytes | Byte-identical | Only difference | Numbers in T458's JSON | JSON values that differ | Replay sha256, first 12 |
|---|---:|---|---|---:|---:|---|
| selfcite.json | 845 | yes |  | 42 | 0 | ab3013d73955 |
| signatures.json | 41062 | yes |  | 1497 | 0 | ec328c7d2dbc |
| signatures.md | 5761 | yes |  |  |  | e4eb978a0f96 |
| measures.json | 1286718 | no | key order | 69254 | 0 | 67e92f483e92 |
| classifier_controls.json | 41474 | yes |  | 722 | 0 | 7c0cdd43db4e |
| classifier_selfcite.json | 74754 | no | key order | 1805 | 0 | ff580fc8d0bc |
| classifier_voynich.json | 21757 | no | key order | 698 | 0 | f22234f2faa1 |
| classifier.md | 1404 | yes |  |  |  | fb2248494e9b |
| t458.svg | 42768 | no | jitter order of 407 dots |  |  | bd04da923813 |

## Stated numbers

| Where | Number | Logged | From T458's files | From the replay | Match |
|---|---|---|---|---|---|
| t458.md:20 | self-citation count A / B, 200 | 3 [3-4] / 4 [3-4] | 3 [3-4] / 4 [3-4] | 3 [3-4] / 4 [3-4] | yes |
| t458.md:20 | Voynich held-out count A / B, 200 | 4 / 4 | 4 / 4 | 4 / 4 | yes |
| t458.md:20 | Bible counts against A, 200 | 3, 3, 3 | 3, 3, 3 | 3, 3, 3 | yes |
| t458.md:20 | Bible counts against B, 200 | 3, 4, 3 | 3, 4, 3 | 3, 4, 3 | yes |
| t458.md:21 | self-citation count A / B, 1000 | 3 [3-3] / 3 [3-4] | 3 [3-3] / 3 [3-4] | 3 [3-3] / 3 [3-4] | yes |
| t458.md:21 | Voynich held-out count A / B, 1000 | 4 / 4 | 4 / 4 | 4 / 4 | yes |
| t458.md:21 | Bible counts against A, 1000 | 3, 3, 3 | 3, 3, 3 | 3, 3, 3 | yes |
| t458.md:21 | Bible counts against B, 1000 | 2, 3, 3 | 2, 3, 3 | 2, 3, 3 | yes |
| t458.md:22 | self-citation count A / B, native | 3 [3-3] / 3 [3-4] | 3 [3-3] / 3 [3-4] | 3 [3-3] / 3 [3-4] | yes |
| t458.md:22 | Bible counts against A, native | 2, 3, 3 | 2, 3, 3 | 2, 3, 3 | yes |
| t458.md:22 | Bible counts against B, native | 2, 2, 3 | 2, 2, 3 | 2, 2, 3 | yes |
| t458.md:26 | S0 calibration and English control pass | True | True | True | yes |
| t458.md:28 | shuffled Voynich passes signature 3, dialect x size cells | 6 of 6 | 6 of 6 | 6 of 6 | yes |
| t458.md:29 | A at 1,000: shuffled against reference bits | .526 against .577 | .526 against .577 | .526 against .577 | yes |
| t458.md:35 | end-to-start at 1,000, Voynich leaf halves | 65-72% | 65-72% | 65-72% | yes |
| t458.md:36 | end-to-start at 1,000, self-citation | 42-54% | 42-54% | 42-54% | yes |
| t458.md:37 | end-to-start at 1,000, Bibles | 21-51% | 21-51% | 21-51% | yes |
| t458.md:43 | C1 | 5 rows .25-.35; top DC_18 | 5 rows .25-.35; top DC_18 | 5 rows .25-.35; top DC_18 | yes |
| t458.md:44 | C2 measures passing | 42 of 42 | 42 of 42 | 42 of 42 | yes |
| t458.md:45 | C3: published rows; mine; same texts | .867; .878; .891 | .867; .878; .891 | .867; .878; .891 | yes |
| t458.md:46 | C4 balanced accuracy | .740 | .740 | .740 | yes |
| t458.md:47 | C5 median; seeds gibberish | .443; 9 | .443; 9 | .443; 9 | yes |
| t458.md:48 | C6 balanced accuracy | .732 | .732 | .732 | yes |
| t458.md:55 | self-citation: whole; blocks; called gibberish | .443 [.394, .508]; .432 [.363, .577]; 89% of 121 | .443 [.394, .508]; .432 [.363, .577]; 89% of 121 | .443 [.394, .508]; .432 [.363, .577]; 89% of 121 | yes |
| t458.md:56 | Voynich A: whole; blocks; called gibberish | .398; .399 [.354, .437]; 5 of 5 | .398; .399 [.354, .437]; 5 of 5 | .398; .399 [.354, .437]; 5 of 5 | yes |
| t458.md:57 | Voynich B: whole; blocks; called gibberish | .364; .362 [.343, .394]; 11 of 11 | .364; .362 [.343, .394]; 11 of 11 | .364; .362 [.343, .394]; 11 of 11 | yes |
| t458.md:59 | Voynich whole and section scores | .34-.44 | .34-.44 | .34-.44 | yes |
| t458.md:66 | cuts of 100-199 words called meaningful | 18% of 33 | 18% of 33 | 18% of 33 | yes |
| t458.md:67 | cuts of 200-299 words called meaningful | 67% of 92 | 67% of 92 | 67% of 92 | yes |
| t458.md:68 | cuts of 300-399 words called meaningful | 92% of 39 | 92% of 39 | 92% of 39 | yes |
| t458.md:69 | cuts of 400+ words called meaningful | 100% of 7 | 100% of 7 | 100% of 7 | yes |
| t458.md:72 | Sanskrit, Pinyin, Toki Pona called gibberish | 6 of 6 | 6 of 6 | 6 of 6 | yes |
| t458.md:77 | block closer to gibberish than self-citation, A; B | 80%; 98% | 80%; 98% | 80%; 98% | yes |
| t458.md:78 | length tie: Voynich A; B | +.09; +.12 | +.09; +.12 | +.09; +.12 | yes |
| t458.md:79 | length tie: self-citation; volunteers; meaningful | -.01; .00; -.13 | -.01; .00; -.13 | -.01; .00; -.13 | yes |
| t458.md:80 | clean runs called gibberish: self-citation; A; B | 21%; 74%; 81% | 21%; 74%; 81% | 21%; 74%; 81% | yes |
| t458.md:83 | one piece bits: A; A+B; B | .209; .234; .281 | .209; .234; .281 | .209; .234; .281 | yes |
| t458.md:84 | signature 3 floors A; B | .29; .25 | .29; .25 | .29; .25 | yes |
| t458.md:85 | net bits of A: pieces; one piece | .063; .087 | .062; .087 | .062; .087 | NO |
| t458.md:89 | lines per seed | 2800 | 2800 | 2800 | yes |
| t458.md:91 | clean form's meaningful texts | 58 of 74; 3 absent, 13 other letters | 58 of 74; 3 absent, 13 other letters | 58 of 74; 3 absent, 13 other letters | yes |
| t458.md:96 | seed 19 equals the archive text | True | True | True | yes |
| t458.md:10 | longest gibberish sample, raw words (480 after cleaning) | 482 | 482 | 482 | yes |
| findings.csv:742 | generator counts: range over A, B at 200 and 1,000 | 3-4 | 3-4 | 3-4 | yes |
| findings.csv:742 | generator median count at 200: A; B | 3; 4 | 3; 4 | 3; 4 | yes |
| findings.csv:742 | generator; Voynich count at 1,000 | 3; 4 | 3; 4 | 3; 4 | yes |
| findings.csv:742 | seeds gibberish at 200 words | 9 of 10 | 9 of 10 | 9 of 10 | yes |
| findings.csv:742 | Voynich blocks called gibberish | 16 of 16 | 16 of 16 | 16 of 16 | yes |
| findings.csv:742 | scores: self-citation; A; B | .443; .398; .364 | .443; .398; .364 | .443; .398; .364 | yes |
| findings.csv:742 | Bibles at 3 or more, 200 and 1,000 words | 11 of 12 | 11 of 12 | 11 of 12 | yes |
| findings.csv:742 | gibberish samples reaching 1,000 words; longest, raw words | 0 of 38; longest 482 | 0 of 38; longest 482 | 0 of 38; longest 482 | yes |
| findings.csv:742 | accuracy floors missed: cut; clean | .740; .732 | .740; .732 | .740; .732 | yes |
| findings.csv:742 | end-to-start at 1,000: Voynich; generator | 65-72%; 42-54% | 65-72%; 42-54% | 65-72%; 42-54% | yes |
| findings.csv:742 | length tie: Voynich; generator | +.09; +.12; -.01 | +.09; +.12; -.01 | +.09; +.12; -.01 | yes |
| plan.md:95 | S0 A: end-to-start %; bits; extremes; R2; CV; words; shape | 71.0; .5856; 3/3; .863; 1.45; 9892; Zipfian | 71.0; .5856; 3/3; .863; 1.45; 9892; Zipfian | 71.0; .5856; 3/3; .863; 1.45; 9892; Zipfian | yes |
| plan.md:95 | S0 B: end-to-start %; bits; extremes; R2; CV; words; shape | 64.3; .4980; 3/7; .805; 1.53; 19640; Intermediate | 64.3; .4980; 3/7; .805; 1.53; 19640; Intermediate | 64.3; .4980; 3/7; .805; 1.53; 19640; Intermediate | yes |
| plan.md:97 | S0 English control: end-to-start %; bits | 31.4; 1.2594 | 31.4; 1.2594 | 31.4; 1.2594 | yes |
| plan.md:32 | premise: median gibberish length, raw words (to the nearest 10) | 280 | 270 | 270 | NO |
| plan.md:62 | premise: gibberish samples of 200+ words, raw (30 after cleaning) | 31 | 31 | 31 | yes |
