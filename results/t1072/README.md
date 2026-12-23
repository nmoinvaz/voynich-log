# T1072: replay of T505 on its own scripts

**Verdict: supported.** T505 reproduces. Every decisive number in F573 and T505's report matches exactly, and the
10 generated texts are byte-identical. The full replay ran; no subset.

## Files

| File in `results/t505/` | Byte-identical | Numbers compared |
|---|---|---|
| 10 texts `k100_*.lines.jsonl` | yes | byte compare |
| `t505.log` | yes | 343, 0 differ |
| `t505_diag.log` | yes | 16, 0 differ |
| `t505.md` | no: lacks the hand-written sections | 231, 0 differ |
| `t505.json` | no: drift values | 753, 39 differ |
| `t505.svg` | no: host line in the footnote | that line only |

`compared.csv` lists all 1,379 compared values. 1,340 match.

## F573

| Quantity | T505 | Replay | Same |
|---|---:|---:|---|
| verdict | refuted | refuted | yes |
| A k000 word-pair MI excess | +.010 | +.010 | yes |
| A k000 edge excess | +.141 | +.141 | yes |
| A k025 word-pair MI excess | +.011 | +.011 | yes |
| A k025 edge excess | +.149 | +.149 | yes |
| A k050 word-pair MI excess | +.015 | +.015 | yes |
| A k050 edge excess | +.174 | +.174 | yes |
| A k075 word-pair MI excess | +.026 | +.026 | yes |
| A k075 edge excess | +.226 | +.226 | yes |
| A k100 word-pair MI excess | +.035 | +.035 | yes |
| A k100 edge excess | +.296 | +.296 | yes |
| B k 1 word-pair MI excess | +.027 | +.027 | yes |
| Voynich A word-pair MI excess | +.060 | +.060 | yes |
| Voynich B word-pair MI excess | +.082 | +.082 | yes |
| walk A edge excess at k 1 | +.296 | +.296 | yes |
| walk B edge excess at k 1 | +.313 | +.313 | yes |
| Voynich A edge excess | +.138 | +.138 | yes |
| Voynich B edge excess | +.250 | +.250 | yes |

The controls, "k 0 byte-identical to T501" and "legal words: pass", also pass in the replayed `t505.log`.

## Hand-written numbers in t505.md

| Quantity | T505 | Replay | Same |
|---|---:|---:|---|
| A k 1 off Voynich word-pair MI | -42.2% | -42.2% | yes |
| A median misses at k 0 | 3 | 3 | yes |
| A median misses at k 1 | 4 | 4 | yes |
| B median misses at k 0 (from t505.log) | 4 | 4 | yes |
| B median misses at k 1 | 5 | 5 | yes |
| A median misses at k .5 | 2 | 2 | yes |
| A word-pair MI excess at k .5 | +.015 | +.015 | yes |
| near-repeats within 25% at every k on A | True | True | yes |
| near-repeats within 25% on B at k 1 | True | True | yes |
| B reaches a third of Voynich B | 0.33 | 0.33 | yes |
| exploratory table cell 1 | +0.002 | +0.002 | yes |
| exploratory table cell 2 | +0.250 | +0.250 | yes |
| exploratory table cell 3 | +0.345 | +0.345 | yes |
| exploratory table cell 4 | +0.222 | +0.222 | yes |
| exploratory table cell 5 | +0.002 | +0.002 | yes |
| exploratory table cell 6 | +0.328 | +0.328 | yes |
| exploratory table cell 7 | +0.260 | +0.260 | yes |
| exploratory table cell 8 | +0.333 | +0.333 | yes |

## Where the replay differs

All 39 differing values are the vocabulary-drift trait in `t505.json`: 35 rho values, at most 0.0002 apart, and
4 p values, each one permutation in 201 apart. No rho comes near the 0.1 that counts as drift, so no miss
count changes. The drift text printed in `t505.md` also matches.

**Cause: the hash seed.** From the code, `js` sums over a set (`scripts/t156_161.py:102`), so its last bits depend on Python's hash seed.
`ranks` breaks tied distances by position (`scripts/t177_183.py:126`), so those bits can reorder ties. The replay's
`-I` leaves the hash seed random, and T505's files do not record the seed it ran under.

`scripts/t1072_hashseed.py` shows it (`hashseed.log`): one text, unchanged across seeds, gives a different rho under
each of seeds 0 to 3, and seed 0 twice gives the same value. No module T505 imports has changed since its scoring
commit `adcce3bd`.

`t505.md`'s "Reading" and "Exploratory" sections were added by hand after the run, so the script does not write
them. The SVG footnote names the machine the graph was drawn on.

## Commands

All exit codes were 0. The three T505 scripts ran unchanged, in about 30 s at 2 workers, `nice -n 10`.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1072_time.py . D/bible W/scripts D` | 0 |
| `sh scripts/t1072_run.sh`: `t505_word_chart.py` | 0 |
| `sh scripts/t1072_run.sh`: `t505_diag.py` | 0 |
| `sh scripts/t1072_run.sh`: `t505_graph.py` | 0 |
| `PYTHONHASHSEED=0,1,2,3,0 python3.14 -P -s -B scripts/t1072_hashseed.py . D/bible W/scripts D` | 0 each |
| `python3.14 -I -B scripts/t1072_compare.py` | 0 |

`W` is the worktree and `D` is `~/Source/voynich-log/dl`. Python runs started in `~/Source/voynich-research`, except
the compare script.

## New scripts

No old script was edited or copied.

- `scripts/t1072_time.py`: times setup and one run per layout, printing seconds only.
- `scripts/t1072_run.sh`: runs T505's three scripts. It adds two links: `replay/t501` to `results/t501` (not
  committed), and a temporary tree so that `t505_diag.py` reads the replayed texts.
- `scripts/t1072_hashseed.py`: recomputes drift under a chosen hash seed.
- `scripts/t1072_compare.py`: writes `compared.csv`.
