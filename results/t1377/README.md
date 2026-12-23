# T1377: recount of T217

**Verdict: supported.** Under the reviewed code's conventions all 26 deciding values match and the
three calls follow: Latin +0.1055 (p 0.002), A +0.0275 (26.1% of Latin's, over the junction bar),
B +0.0185 (17.5%, junction-like). Token and cell counts are exact. The model 3 rows were not run.

The A call rests on choices that neither the report nor the task row states. See below.

| Text | Tokens / cells | Excess, T217 | Excess, recount | Seed-4 replay | Share, T217 | Share, recount |
|---|---:|---:|---:|---:|---:|---:|
| Latin | 4,591 / 107 | +0.1056 | +0.1055 | +0.1056 | 100% | 100% |
| A | 4,359 / 143 | +0.0272 | +0.0275 | +0.0272 | 26% | 26.1% |
| B | 12,113 / 291 | +0.0185 | +0.0185 | +0.0185 | 18% | 17.5% |

The replay reuses the reviewed seed and draw order and decides nothing. It gives the logged
excess to four places and p 0.002.

## Loader

The committed loader (letters in `{...}` kept) is judged and reproduces every count. Deleting
those letters fails five counts (`checks.csv`, last two columns), so the logged run kept them.

## Blind pass

Committed before the reviewed code was opened (`blind.txt`). It did not reproduce the counts:

| Text | Tokens / cells | Excess | Share |
|---|---:|---:|---:|
| Latin (Vulgate) | 4,358 / 105 | +0.0991 | 100% |
| A | 3,823 / 146 | +0.0285 | 28.7% |
| B | 11,395 / 283 | +0.0186 | 18.7% |

The three calls held in the blind pass too.

## Unstated steps

`unstated.csv` changes one at a time from the reviewed reading. It was made after the blind pass.

| Step | Reviewed code | Other reading | Effect of the other reading |
|---|---|---|---|
| Glyph unit | `ch sh cth ckh cph cfh` are one glyph | EVA letters | A 31.3%, B 14.8%; calls hold |
| One-glyph words | not tokens (empty stem) | tokens | **A 23.2%, junction-like**; B 20.6% |
| Latin source | Vulgate (`Latin.xml`) | Pliny | **A 22.6%, junction-like**; B 15.2% |
| Latin layout | B's paragraphs, wrapped at scaled line width | same word count per line | A 26.7%, B 17.9%; calls hold |
| Unreadable word | removed, its neighbors pair up | no pair across it | A 26.5%, B 17.9%; calls hold |
| Braced letters | kept | deleted | A 25.7%, B 17.2%; calls hold |

These matched the blind reading: paragraph loci only, first option of `[x:y]`, a line is a locus,
MI in bits weighted by cell size, p = (1 + hits) / 501.

The row says "words not first on their line" and names no exclusion. The code also drops
one-glyph words. Kept, they give 4,824 A tokens against the logged 4,359, and A falls under the
25% bar. "A misses the junction bar by 1 point" holds only with them dropped.

## Text

No number printed in `results/t217_218.md` or F215 is wrong. One omission: neither
`results/t217_218.md:1-8` nor `tasks.csv:218` says that one-glyph words are dropped, that bench
and gallows groups count as one glyph, or which Latin text and line breaking were used.

## Runs

Python 3.14 standard library, one process at nice 10, from `results/t1377/`:

| Command | Exit | Output |
|---|---:|---|
| `python3.14 -I -B ../../scripts/t1377_recount.py > blind.txt` | 0 | `blind.txt` |
| `python3.14 -I -B ../../scripts/t1377_judge.py > judged.txt` | 0 | `judged.txt`, `checks.csv` |
| `python3.14 -I -B ../../scripts/t1377_unstated.py` | 0 | `unstated.csv` |

Each was run twice. The outputs are byte-identical.

Before the counts, the view of the T217 section also showed the T218 table below it.
