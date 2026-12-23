# T1275: independent recount of T686

**Verdict: undecided.** Nine deciding values cannot be computed from the text the rule names. No check fails.

## Why it cannot run

`voynich_phase6/data/timm_generated_text.txt` holds 1,200 lines (seed 19). T686's counts are on 4,800 lines
(seeds 19, 1, 2, 3), and the rule forbids a new generator run. This was stated in `plan.md` before any count.

## Deciding rows

| Value | T686 | Recount |
|---|---:|---:|
| Voynich excess pairs ZL3b, GC2a, IT2a | 10, 7, 8 | 10, 7, 8 |
| Voynich same-opening O/E A, B | .387, .579 | .387, .579 |
| Timm 4,800 eligible, powered, excess | 116, 60, 0 | cannot run |
| Timm own paragraphs powered, excess | 36, 0 | cannot run |
| Nearest o>p O/E, BH-p | 1.41, .056 | cannot run |
| Timm 4,800 same-opening O/E, MI z | .991, 10.29 | cannot run |

The other computable values also pass. They include every O, E, tail, p, BH-p and pass cell of the three
Voynich tables (267 rows), and the seed 19 controls (64 eligible, 13 powered, same-opening 1.036).
All rows are in `checks.csv`.

## Exploratory: the 4,800 lines rebuilt from stored runs

This does not change the verdict.

T1063's stored 2,800-line runs (`results/t1063/replay/selfcite_seed{19,1,2,3}.lines.jsonl`) give lines 1 to 1,199
of each 1,200-line run; seed 19's agree with the named text. Only the opening of line 1,200 is missing for seeds
1, 2 and 3. Exactly one choice (ch, a, ch) matches the sha256 of the coded openings in T686's `check.json`, so
the pair test ran on T686's exact input. No generator was run.

| Value | T686 | Recount |
|---|---:|---:|
| Eligible, powered, excess | 116, 60, 0 | 116, 60, 0 |
| Shortages k>p, p>k | 5/20.6, 6/22.9 | 5/20.6, 6/22.9 |
| Nearest o>p O/E, BH-p | 1.41, .056 | 1.41, .056 |
| Same-opening O/E | .991 | .991 |
| Opening MI z (3 SE = .41) | 10.29 | 10.49 |

The own-paragraph cut (36 powered, 0 excess) stays unchecked: the paragraph starts are in no stored text.

## How it was run

Mac, Python 3.14, standard library, one process, `nice -n 10`. The issue named surface-laptop-4 and Python 3.10.
`OUT` is a scratch folder; two of them were compared with `cmp`.

| Command (`python3.14 -I -B`) | Exit | Two runs |
|---|---:|---|
| `scripts/t1275_blind.py` | 0 | run once |
| `scripts/t1275_recount.py OUT` | 0 | `counts.json` identical |
| `scripts/t1275_explore.py OUT` | 0 | `explore.json` identical |
| `scripts/t1275_checks.py OUT` | 0 | `checks.csv` identical |
| `scripts/t1275_toggles.py` | 0 | run once |

Order: `plan.md` (c08f6773), blind pass (d9f61f38), then T686's and T677's code and what it imports, then the
counts (da2adb24).

The blind pass, before the code was read, differed: Voynich excess 21, 22, 18; seed 19 72 eligible, 15 powered,
same-opening 1.029; A .382, B .562. The differences come from the unstated steps in `unstated.csv`.

## Text slips

| File and line | Slip |
|---|---|
| `results/t686/gate.md:12-17` | The Voynich classes are headed "commonest first". They are T658's fixed list. By line openings the order is d y o q s t p sh ch k l, so f is named and the commoner l is not. |
| `results/t686/plan.md:30-31` | Openings are said to be coded (bench gallows merged, `other`). Same-opening O/E and MI z (lines 54-55) use the raw first glyph. |
