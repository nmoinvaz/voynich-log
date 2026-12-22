# T796: rerun of the eight flagged findings (#399)

**Answer.** Each producer, run unedited under the logged-era brace reader, reproduces its logged result file byte for byte, except T154, whose result file was already rerun under the current reader in T155. Under the current reader six findings' numbers move (F050, F095, F106, F112, F119, F125); no finding's verdict changes by its own rule.

## Acceptance

| Item | Result |
|---|---|
| Reproduced under the logged-era reader | 7 of 8 byte-identical to the logged result file (F050, F095, F106, F112, F119, F125, F138). F150: `results/t154.md` is the current-reader output; the logged-era run is byte-identical to `results/t154_before_ligature_fix.md` |
| Rerun under the current reader | 8 of 8, exit 0 |
| Per-finding table | `tables.md` (logged, logged-era, current values and the rule's call), `calls.csv` |
| Verdict changes | 0 |
| Rows to correct | `rows.md`: F050, F095, F106, F112, F119, F125 (numbers only) |
| F123 control rows with the real chant file | unchanged: the T126 section is identical to T785's under both readings (hymns 1.48x p 0.159, Dante 0.62x, Voynich A 0.27x, B 0.66x) |

## Calls

| Finding | Rule | Logged-era | Current | Call |
|---|---|---|---|---|
| F050 | scribal-like if Voynich across < 50% of within and languages >= 80% | A -9%, B 6% | A -6%, B 7% | supported, unchanged |
| F095 | refuted if chant across >= 70% | chant 89/79/80% | same | refuted, unchanged; Voynich A -6%, B 7% |
| F106 | rhyme-like >= 1.3x with p < 0.01; refuted if all < 1.1x | max B lag 3 1.14x p 0.020 | 1.15x p 0.010 | undecided, unchanged |
| F112 | assonance-like >= 1.2x p < 0.01; refuted if both < 1.1x | A 1.02x, B 1.01x | same | refuted, unchanged |
| F119 | explained if kept >= 50%; not if <= 20% | 3% | 2% | not explained, unchanged |
| F125 | custos-like >= 1.5x p < 0.01; refuted if < 1.1x | A word 1.22x | 1.21x | undecided, unchanged |
| F138 | song-like kept <= 30% and last >= 1.0%; not if kept >= 60% in both | Latin 22%/0.6%, Hebrew 17%/0.6% | identical | undecided, unchanged |
| F150 | decoration if a transform brings title words within 10 points of ordinary and above mid-line, p < 0.01 | A 60.9% vs 79.0%, ordinary 81.4% | A 60.9% vs 80.3%, ordinary 80.6% | refuted, unchanged |

## Method

- `scripts/t796_rerun.py` runs a producer as T785's wrapper does and, for `discard`, rewrites the brace line of `vx.py` and of `t130_133.py` (zl_lines) in memory. T785's wrapper patched vx only; T138 and T154 read through zl_lines. No old script is edited.
- `scripts/t796_run.sh` runs the 16 jobs, 4 at a time at nice -n 10, and T123 under T785's two unpatched readings with the real `dl/cantus/csv/chant.csv`.
- `scripts/t796_tables.py` extracts the values from the raw outputs and applies each rule.
- First attempt: four producers stopped on the missing `dl/bible/Vietnamese.xml` and `dl/cantus/csv/chant.csv`. A stand-in run was dropped and not committed when both files arrived (sha256 f655bc5b and 9acc94ce, matching the coordinator's cache). Everything here is the clean rerun.

## Findings that bear on other rows

- T123's chant table with the real file: genre_h 85 chants / 7 pairs, genre_a 6,965 / 5,547 = 234%, genre_r 2,275 / 1,850 = 180%. F882's empty-chant run showed zeros there. The logged `results/t123_126.md` and F120 already match the real-file output; nothing to correct. T785's note "F123 unchanged" stands.
- Sibling tables in the same producers also move between the readings: T110, T113, T116, T121, T129, T138, T139 and T141 rows (`diff results/t796/raw/discard/X.md results/t796/raw/current/X.md`). Their findings (F107, F110, F113, F118, F126, F136, F137, F139) were below the 2% flag in T792 and are not judged here.
- F106 B lag 3 reaches p 0.010 under the current reader; the rule needs 1.3x first, so the call holds.

## Files

- `plan.md`, `tables.md`, `calls.csv`, `rows.md`
- `raw/discard/`, `raw/current/`: outputs, logs, `.done` (exit code and seconds); `raw/unpatched/`, `raw/unpatched-discard/`: T123 with the real chant file
- Scripts: `scripts/t796_rerun.py`, `scripts/t796_run.sh`, `scripts/t796_tables.py`
