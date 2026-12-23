# T1446: recount of T094

**Verdict: supported.** All 48 deciding values match under the reviewed code's
conventions and the committed brace rule. The control passes 2 of 4 bands, so
it fails, and the call stays control-failed.

| Corpus | Band | Label types | On 2+ pages | Other types | On 2+ pages |
|---|---|---:|---:|---:|---:|
| Dioscorides | 1 | 70 | 0.0% | 17,694 | 0.0% |
| Dioscorides | 2-3 | 178 | 59.0% | 6,595 | 71.2% |
| Dioscorides | 4-9 | 295 | 83.4% | 3,132 | 96.5% |
| Dioscorides | 10+ | 128 | 99.2% | 1,751 | 100.0% |
| Voynich | 1 | 63 | 0.0% | 4,680 | 0.0% |
| Voynich | 2-3 | 70 | 98.6% | 1,074 | 98.4% |
| Voynich | 4-9 | 74 | 100.0% | 530 | 100.0% |
| Voynich | 10+ | 140 | 100.0% | 348 | 100.0% |

## Blind pass

`blind.csv`, committed before the reviewed code was opened, did not reproduce
the counts. It still failed the control (2 bands) and gave Voynich 0 bands.
The gap comes from the unstated steps below, mainly the Dioscorides tokenizer.

## Brace rule

F154 was logged after T155 (F152) made the shared reader keep brace letters,
and the committed reader reproduces every value. With paragraph braces deleted,
8 of the 16 Voynich values differ; no call changes.
See the `pre_t155_reader` column of `checks.csv`.

## Unstated steps

`unstated.csv` lists them with their effect; `effects.csv` has each one
switched alone from the reviewed conventions. None changes the control outcome.

## Text notes

- `findings.csv:155` says "plant names", and
  `results/t093_094_145_146_148.md:18-21` says "chapter titles as labels". The
  code takes the first word of each of 834 chapters. That gives 671 types,
  including articles and verbs (ο 25 chapters, και 19, η 16, το 11,
  σκευαζεται 6) and λιθος, "stone", 12. Chapters also cover animals, minerals
  and preparations. The control is weaker than the wording suggests.
- `tasks.csv:95` says "chapter title words"; the code takes one word.
- `findings.csv:155` says Voynich label words spread "exactly like other
  words". The 2-3 band is 98.6% against 98.4%, and the two higher bands sit at
  100%, where the measure cannot separate anything.
- Band 1 is 0% for both groups by construction, so passing 3 of 4 bands needs
  all three other bands. F154 notes the construction but not this.

The name list above was not repaired or rerun.

## Run

```sh
nice -n 10 python3.14 -I -B scripts/t1446_recount.py ~/Source/voynich-log/dl results/t1446
nice -n 10 python3.14 -I -B scripts/t1446_recount.py ~/Source/voynich-log/dl <scratch>
cmp results/t1446/recount.csv <scratch>/recount.csv
cmp results/t1446/checks.csv <scratch>/checks.csv
cmp results/t1446/effects.csv <scratch>/effects.csv
```

All five commands exit 0, and the two runs' printed output (`run.txt`) is
identical. Python standard library, one process. The issue names Python 3.10
and another machine; this ran on 3.14 on macOS.

Inputs (SHA-256):

| File | Hash |
|---|---|
| `dl/ivtff/ZL3b-n.txt` | `bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc` |
| `dl/dioscorides/dioscorides.xml` | `e2a2175c5ca1c1a2313c5816bc79c7fa1c9103766fcad193356d0c13ce6746bc` |
