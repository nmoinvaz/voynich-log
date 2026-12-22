# T796: rows to correct (findings.csv untouched)

No verdict label changes. Six rows hold numbers from the logged-era reader and move under the current one; F138 and F150 need nothing.
Values are the current reader's. `finding` is the sentence, `key_numbers` the number cell.

| Row | Field | Logged | Current |
|---|---|---|---|
| F050 | finding | A -9%, B 6% of the within-line effect | A -6%, B 7% |
| F050 | key_numbers | within A +0.119, B +0.250; across A -0.010, B +0.016 | within A +0.143, B +0.259; across A -0.009, B +0.019 |
| F095 | key_numbers | Voynich A -9%, B 6% | Voynich A -6%, B 7% |
| F106 | finding | shuffle rates (0.96-1.14x); Only B lag 3 reaches 1.14x (p 0.020) | shuffle rates (0.97-1.15x); Only B lag 3 reaches 1.15x (p 0.010) |
| F106 | key_numbers | Voynich A 1.01/1.06/0.96x, B 1.02/0.98/1.14x | Voynich A 1.01/1.07/0.97x, B 1.04/0.99/1.15x |
| F112 | key_numbers | A 1.02x (p 0.32), B 1.01x (p 0.44) | A 1.02x (p 0.31), B 1.01x (p 0.42) |
| F119 | finding | B keeps 3% across lines | B keeps 2% |
| F119 | key_numbers | all lines 6% (2,385 pairs); without adjusted ends 3% (1,681) | all lines 7% (2,384 pairs); without adjusted ends 2% (1,687) |
| F125 | finding | A's last word shares its first glyph with the next line 1.22x (p 0.005) | 1.21x (p 0.005) |
| F125 | key_numbers | A 1.00x / 1.22x; B 1.11x / 1.02x | A 1.00x / 1.21x; B 1.11x / 1.02x |
| F138 | none | T140 section identical under both readings | |
| F150 | none | row already holds the current reader's numbers (T155 reran T154); `results/t154_before_ligature_fix.md` holds the old ones | |

Result files: `results/t056.md`, `t095_100.md`, `t109_112.md`, `t113_116.md`, `t117_122.md` and `t127_129_092.md` hold logged-era numbers; the current reader's output is in `results/t796/raw/current/`. `results/t154.md` already matches it.
Task rules in `tasks.csv` that quote Voynich numbers: T098 "(Voynich A -9%, B 6%)" becomes "(Voynich A -6%, B 7%)".

Caveats on the F106 row: B lag 3 p moves from 0.020 to 0.010. Its rule needs 1.3x for rhyme-like and under 1.1x for refuted, so the call stays undecided.
