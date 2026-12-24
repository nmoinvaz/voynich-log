# T1750: recount of T340 (F369)

**Verdict: supported.** All 27 deciding rows in checks.csv pass, and every recount equals its target
(the F369 range 1-3 recounts as 1-2, see below). Gates A and B pass; B reads "no post-hoc null word
types above the detection limit"; A stays control-failed (power). No failing case.

| Layout | Seed | Types (T340 / recount) | Flags | Flagged |
|---|---:|---|---|---|
| A | 1 | 108 / 108 | 0 / 0 | - |
| A | 2 | 108 / 108 | 0 / 0 | - |
| B | 1 | 258 / 258 | 0 / 0 | - |
| B | 2 | 259 / 259 | 1 / 1 | olo / olo |

Also equal: positives 10/12 (A) and 12/12 (B), Voynich 0 and 0, T331 s9 0 and 0, plain Latin in
layout 1, 2 (fresh offsets) and 1, 1 (N1b offsets).

## Blind pass

Committed before any t340 code was read (blind.txt). Its choices differ from the reviewed code, so
its counts differ: types 104, 104, 264, 264; verbose flags 1 (qokolt), 1 (yar), 0, 1 (olo); positives
9/12 and 12/12; plain Latin 1, 0 (fresh) and 0, 1 (N1b). All four verbose flag counts are within the
planned tolerance, and no layout fails the gate.

The tolerance for single-draw flag counts is wide (about 4 to 6 flags), so it would not have caught
a gate failure. The verdict rests on the exact match under the reviewed convention.

## Unstated steps

unstated.csv reverts one convention at a time.

- Loader (words with a non-letter dropped, @ and page change start a paragraph, <$> ignored): changes
  tokens, types (112, 112, 257, 257) and removes the olo flag.
- Latin text (bibl and head dropped, j to i, v to u): 78499 words against 76828; types 102, 102, 258,
  258; flags unchanged.
- Cipher details (merge tie-break, ranking order, letters counted over all Latin): removes the olo
  flag.
- Smoothing cells, order of planted insertions: no effect on the values shown.
- Books 20-27 are shorter than the offsets, so positions wrap. Neither report says so. The blind
  pass guessed the same.

The olo flag depends on the loader and cipher conventions. The gate (at most 1 flag) holds in every
variant tried.

The loader in scripts/t130_133.py has one commit, older than T340, so no older loader was needed.

## Text slips

- findings.csv line 370 (F369): "Latin in plain letters raised 1-3". Under the N1c rule it raised 1-2.
  The 3 is the N1b-rule count for layout B at the N1b offset (exploratory_n1b.txt, and the last
  column of results/nulls/n1c.md).
- results/t340.md line 5: column "Types >= 10 tokens" counts types with at least 10 mid-line tokens.
- scripts/t340_verbose_latin.py line 2: "a seeded shuffle of ties". The code shuffles every rank band
  of 3, tied or not.

## Independence and limits

- The T331 s9 rows score the stored text results/nulls/t331_{A,B}_s9.json. After the blind pass,
  scripts/nulls_gen.py (seed 9, rate .05) regenerated both files byte for byte. That generation is
  the reviewed code, not independent.
- Exploratory: scripts/t340_verbose_latin.py, run after the counts were committed, reproduces
  results/t340.md byte for byte.

## Commands (all exit 0)

    nice -n 10 python3 -B scripts/t1750_recount.py > results/t1750/blind.txt
    nice -n 10 python3 -B scripts/t1750_reviewed.py > results/t1750/reviewed.txt
    nice -n 10 python3 -B scripts/t1750_unstated.py > results/t1750/unstated.txt
    PYTHONHASHSEED=0..4 python3 scripts/t1750_recount.py, t1750_reviewed.py  (cmp: identical)
    python3 -B scripts/nulls_gen.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible <scratch>/work ~/Source/voynich-log/dl {A,B} 0.05 9
    python3 -B scripts/t340_verbose_latin.py ~/Source/voynich-research ~/Source/voynich-log/dl/bible <scratch> ~/Source/voynich-log/dl <scratch>/t340.md
