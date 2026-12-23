# T1569: recount of T099 and T100

**Verdict: supported.** All 36 deciding values match, and both calls follow: chant is
language-like on near-variant reuse (T099, refuted) and does not bunch mid-frequency units
(T100, refuted). Every value of the two columns in results/t095_100.md reproduces at its
printed precision under the reviewed code's conventions.

| Text | Units | Excess T099 / recount | Bunching T100 / recount |
|---|---:|---:|---:|
| Voynich A | 11,232 | +2.8 / +2.76 | 1.19 / 1.187 |
| Voynich B | 23,039 | +3.1 / +3.14 | 1.64 / 1.640 |
| Timm generator | 10,832 | +4.1 / +4.09 | 1.28 / 1.285 |
| Latin | 30,000 | +0.0 / +0.00 | 0.75 / 0.748 |
| Italian | 30,000 | +0.5 / +0.53 | 0.89 / 0.892 |
| German | 30,000 | +0.3 / +0.27 | 0.81 / 0.811 |
| Finnish | 30,000 | +0.5 / +0.47 | 0.98 / 0.975 |
| Vietnamese | 30,000 | +0.1 / +0.14 | 0.87 / 0.872 |
| Chant, word | 27,778 | +0.2 / +0.19 | 0.85 / 0.850 |
| Chant, syllable | 64,531 | -0.7 / -0.66 | 0.60 / 0.598 |
| Chant, neume | 72,340 | -0.6 / -0.57 | 0.75 / 0.751 |

## Loader

The logged Voynich counts need the reader that deletes letters inside {...}. The committed
reader keeps them (checks.csv, rows "committed loader", not deciding):

| Text | Units | Excess | Bunching |
|---|---:|---:|---:|
| Voynich A | 11,194 | +2.76 | 1.16 |
| Voynich B | 22,996 | +3.15 | 1.73 |

The two unit counts are the only failing rows in checks.csv. Neither call changes.

## Order of work

1. plan.md was committed before any outcome measure.
2. The blind pass (blind.csv) was committed and pushed before reading the code. Voynich,
   Timm and language values were close. The chant sample was wrong: no filter tried gave
   the reported 1,659 chants.
3. The reviewed code was read and t1569_recount.py written without importing it.
4. Its first run failed the three chant unit counts by 7, 1 and 1 (checks_first.csv). The
   cause was in the recount's tokenizer, which split words at characters the reviewed code
   ignores. This was fixed after seeing the counts, and the run repeated.

The unstated steps are in unstated.csv.

## Draws

The code uses 5 shuffles for the excess and 10 for bunching. The recount uses the same
seeds, so agreement is near exact by construction. As a check apart from those seeds, 200
other shuffles (values.csv, `_wide` columns) give the same two calls. The largest moves are
Vietnamese excess (+0.14 to +0.04) and Voynich B bunching (1.64 to 1.59).

No value depends on set or dict order.

## Commands

From the branch root, Python 3.14, standard library only.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1569_blind.py results/t1569/blind.csv` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1569_recount.py results/t1569 > results/t1569/run.log` | 0 |
| `nice -n 10 env PYTHONHASHSEED=1 python3.14 -B -s scripts/t1569_recount.py <scratch> > <scratch>/run.log` | 0 |

`cmp` finds checks.csv, values.csv and run.log identical between the two recount runs.

## Text slips

- findings.csv:98 (F097): "0.60-0.85, below even languages" is wrong. Chant words (0.85)
  are above Latin (0.75) and German (0.81), and neumes (0.75) equal Latin.
- findings.csv:97 (F096): "page assembly differs" is not why Voynich A is +2.8% here and
  +2.4% in T054. The pages are the same. T099 counts edits on glyphs (ch, sh as one symbol)
  and T054 on EVA letters. With letters on the same pages the recount gives +2.4%.
