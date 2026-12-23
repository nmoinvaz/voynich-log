# T1497: recount of T048's genre screen for next-word repeats

**Verdict: supported.** All 58 deciding values match and the call follows: none of the eight texts
has both next-word ratios inside the Voynich band. It also holds for 30 other one-off seeds.

## Judged values

| Text | Words | Exact | One-off | Excess (points) | Both in band |
|---|---:|---:|---:|---:|---|
| Apicius | 7,733 | 0.20 | 0.58 | +0.2 | no |
| Macer | 13,967 | 0.00 | 0.88 | -0.1 | no |
| Dioscorides | 30,000 | 0.34 | 1.65 | +0.9 | no |
| Liber iuratus | 30,000 | 0.05 | 1.98 | +0.8 | no |
| Genealogies | 5,209 | 0.16 | 0.49 | -0.5 | no |
| Census lists | 3,923 | 0.00 | 0.09 | -0.7 | no |
| Psalm litany | 2,230 | 0.00 | 0.04 | -1.5 | no |
| Bible narrative | 30,000 | 0.05 | 0.33 | -0.0 | no |

Band: exact 0.89-1.60, one-off 1.00-1.70. Voynich excess: A +2.4, B +2.8.

## Loaders

The history here holds one version of each loader. The logged excess (+2.4 and +2.8) reproduces
with the loader that deletes letters inside {...}, as `vx.lines` did when T054 ran. The committed
`vx.lines` keeps them and gives +2.5 and +2.9. The band code still deletes them.

| Value | Deleted (judged) | Kept |
|---|---:|---:|
| Band exact | 0.89-1.60 | 0.89-1.60 |
| Band one-off | 1.00-1.70 | 1.04-1.71 |
| Excess A / B | +2.4 / +2.8 | +2.5 / +2.9 |

The kept-letter values also pass the draw tolerance. No call depends on the loader.

## Other readings (not judged)

| Reading | Exact | One-off | Both in band |
|---|---:|---:|---|
| Dioscorides without footnotes | 0.00 | 0.45 | no |
| Dioscorides ratios on 30,000 words | 0.27 | 1.60 | no |
| Liber iuratus ratios on 30,000 words | 0.08 | 1.91 | no |
| Psalm chapters 118 and 135 only | 0.00 | 0.04 | no |

The blind pass (blind.tsv) also found no text with both ratios in the logged band. Its values differ
where unstated.csv says.

## Draw dependence

The one-off ratio samples its null. Over seeds 1-30, Dioscorides ranges from 1.54 to 1.77 and is
inside 1.00-1.70 in 20 of 30. Macer is inside in 11 of 30. Both fail on the exact ratio, so the
call holds.

## What ran

All with python3.14 under nice -n 10. DL is ~/Source/voynich-log/dl and ARCHIVE is
~/Source/voynich-research at 816e49d8.

| Command | Exit |
|---|---:|
| `python3.14 -I -B scripts/t1497_blind.py DL ARCHIVE > results/t1497/blind.tsv` | 0 |
| `python3.14 -I -B scripts/t1497_recount.py DL ARCHIVE results/t1497` | 0 |
| `python3.14 -I -B scripts/t1497_checks.py results/t1497` | 0 |
| `env PYTHONHASHSEED=1 python3.14 -B -s scripts/t1497_recount.py DL ARCHIVE results/t1497` | 0 |
| `cmp` of recount.json and checks.csv between the two runs | 0 |

After the recount, and not part of the verdict: the reviewed script's output was byte-identical to
results/t048_055.md, and the 14 reference ratios recomputed here equal results/compare8_cache.json.

## Text slips

- results/t048_055.md:6 calls the Liber iuratus stream Latin. dl/magic/juratus.htm is an English
  transcription beside a modern English version, with editorial text. In the 20,000 words scored,
  "the" occurs 1,556 times, "of" 930, "and" 724 and "et" 127. findings.csv:58 ("magic (Liber
  iuratus 0.05)", limit "Latin/Greek only") carries it over.
- results/t048_055.md:9 says Psalm 119 and Ps 136. scripts/t048_055_genres.py:24 keeps chapters
  118, 119, 135 and 136 of a Vulgate-numbered file, which adds Hebrew Psalms 120 and 137.
- results/t048_055.md:5,6,10 print 30,000 words. The two ratios use the first 20,000
  (scripts/numeral_tables.py:98, scripts/slot_types.py:28). The excess uses all 30,000.
- results/t048_055.md:11 prints the Voynich excess as if computed there.
  scripts/t048_055_genres.py:33 types it as a fixed string taken from T054.
