# T1742: independent recount of T153's odd-spelling census

**Verdict: supported.** Under the loader the values were logged with (letters inside `{...}` deleted) and the scorer as T153's code ran it, every deciding value matches to its printed digit. Two plan defects are listed below. They do not fail a check.

## What was tested

T153 (F148) says the top 5% of words by bits per glyph carry more reading-problem flags than the rest: any flag 58.5% against 44.0%, IT differs 13.4% against 4.7%, alternatives 7.2% against 1.4%, ligature dropped 5.5% against 0.8%, rare code 1.3% against 0.3%, uncertain space 19.1% against 13.1%. Everything is a deterministic count, so there are no draws and no standard errors. Tolerance: exact counts, shares equal at the printed digit (`plan.md`).

## Order of work

1. `plan.md` with tolerances and blind defaults, written before any count.
2. Controls (`controls/controls.csv`, `scripts/t1742_controls.py`): 16 checks, all pass. The first run had 3 failures. All were mistakes in my synthetic fixtures (a planted word that differed by design, a comma replaced inside a locus id), not in the counter. I fixed the fixtures and reran before touching the manuscript.
3. Blind recount (`blind.csv`, `blind_run/`) from my own defaults, before opening `scripts/t153*`, `anomaly_map.py` or `t130_133.py`. It matched 34,271 words (by coincidence, see `unstated.csv`) but failed 12 of 14 deciding rows, including the threshold (+2.27 against +1.53). My scorer and IT alignment differed from T153's.
4. Read the reviewed code. Recount with its conventions in `scripts/t1742_reviewed.py` (my own code, not imported from T153), results in `run1/`.

## Results (deciding rows, loader `del`, scorer bound to B's tables as logged)

| Value | Logged (odd / other) | Mine (odd / other) | Result |
|---|---|---|---|
| words matched | 34,271 | 34,271 | match |
| odd threshold | +1.53 | +1.53 | match |
| odd set | not printed | 1,720 words | |
| alternative reading | 7.2 / 1.4 | 7.2 (124/1720) / 1.4 (450/32551) | match |
| ligature or odd glyph dropped | 5.5 / 0.8 | 5.5 (95/1720) / 0.8 (260/32551) | match |
| rare glyph code | 1.3 / 0.3 | 1.3 (22/1720) / 0.3 (85/32551) | match |
| uncertain space | 19.1 / 13.1 | 19.1 (329/1720) / 13.1 (4261/32551) | match |
| IT reads it differently | 13.4 / 4.7 | 13.4 (230/1720) / 4.7 (1523/32551) | match |
| any flag | 58.5 / 44.0 | 58.5 (1006/1720) / 44.0 (14330/32551) | match |
| IT splits the line (not deciding) | 37.9 / 33.6 | 37.9 / 33.6 | match |
| Part 2 gate (Dioscorides control) | FAILS, p 0.11 | FAILS, p 0.11 | match |

All 42 rows in `run1/checks.csv` pass. Hash seeds 0 to 4 give byte-identical outputs (no value depends on set or dict order). Two full runs are byte-identical.

## Committed loader beside it (not deciding)

The task row quotes `t153_before_ligature_fix.md`. The current `results/t153.md` prints other values, and F148's text still cites the old ones. My recount with letters inside `{...}` kept reproduces the current report exactly: 34,190 words, threshold +1.54, any flag 60.2 / 44.7, alternative 7.3 / 1.4, ligature 7.3 / 0.5, rare 1.0 / 0.2, space 19.1 / 13.1, IT differs 11.4 / 4.3, split 39.3 / 34.6. Part 2 also matches both reports (Voynich herbal rows 59 title words, p 0.028 before the fix and 58 words, p 0.025 after).

## Plan defects (unstated steps, `unstated.csv`)

1. The scorer is unstated in the row and reports ("bits per glyph"). The logged numbers need T153's code as it ran: every word, Currier A and B, is scored by B's tables, because the table-building loop in `scripts/anomaly_map.py` binds its closures to the last language. With each language scored by its own tables, the same rule gives other values (exploratory, `run1/seed0/*_own.txt`):

| Loader | Scorer | Threshold | Alt | Lig | Rare | Space | IT differs | Any |
|---|---|---:|---|---|---|---|---|---|
| del | B's tables (logged) | +1.53 | 7.2 / 1.4 | 5.5 / 0.8 | 1.3 / 0.3 | 19.1 / 13.1 | 13.4 / 4.7 | 58.5 / 44.0 |
| del | own tables | +1.40 | 7.1 / 1.4 | 5.2 / 0.8 | 1.3 / 0.3 | 20.0 / 13.0 | 14.2 / 4.6 | 59.6 / 44.0 |
| keep | B's tables | +1.54 | 7.3 / 1.4 | 7.3 / 0.5 | 1.0 / 0.2 | 19.1 / 13.1 | 11.4 / 4.3 | 60.2 / 44.7 |
| keep | own tables | +1.41 | 7.2 / 1.4 | 6.5 / 0.5 | 1.0 / 0.2 | 19.7 / 13.1 | 12.4 / 4.2 | 60.9 / 44.7 |

The direction and size of the gap between odd and other words hold under every row. The exact printed values hold only under the bound scorer.

2. The IT flag rule is unstated. Lines where IT has a different word count get only the "splits" flag and are never compared word by word. A word-by-word alignment gives 45.1% against 12.7% (blind run). The logged 13.4 / 4.7 reads "IT differs" as "same line length, different word".
3. The row says "ligature or odd glyph dropped". The code flags only words with `{...}`. Odd glyphs (`?`, `'`, `@`) never reach the counts, because words that do not fully match `[a-z]+` are removed first.

## Files

- `plan.md`, `blind.csv`, `blind_run/` (my pre-reading counts), `unstated.csv`
- `controls/controls.csv`
- `run1/`: `checks.csv`, `seed0..4/` (json and text per loader and scorer, part 2 tables)
- `scripts/t1742_census.py` (blind), `t1742_blind.py`, `t1742_controls.py`, `t1742_reviewed.py`, `t1742_part2.py`, `t1742_checks.py`, `t1742_run.sh`

## Commands (worktree root, no `-I`/`-E`; exit 0 for all)

```
python3 -B scripts/t1742_controls.py results/t1742/controls
PYTHONHASHSEED=0 nice -n 10 python3 -B scripts/t1742_census.py dl/ivtff results/t1742/blind_run --variant AB pooled Ball
python3 -B scripts/t1742_blind.py results/t1742/blind_run/census_AB_pooled_Ball_del.json results/t1742/blind.csv AB
bash scripts/t1742_run.sh dl results/t1742/run1
```

Nothing was committed or pushed (no credentials on this machine); `plan.md` is on disk only.
