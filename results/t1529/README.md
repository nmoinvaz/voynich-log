# T1529: recount of T137 (first glyph by word position)

**Verdict: supported.** All 42 deciding rows pass under the reviewed code's conventions
and the reader as it ran when T137 was logged. All 8 observed shares match at the printed
digit. No position 2 to 4 shows avoidance (ratio <= 0.8, p < .01) in A or B; position 1
does in both.

| Language | Position | Pairs | Real | Shuffled | Ratio | p |
|---|---:|---:|---:|---:|---:|---:|
| A | 1 | 1,443 | 4.9% | 12.2% | 0.40 | .005 |
| A | 2 | 1,431 | 16.8% | 17.0% | 0.99 | .408 |
| A | 3 | 1,375 | 15.1% | 15.4% | 0.98 | .323 |
| A | 4 | 1,255 | 16.3% | 15.1% | 1.08 | .935 |
| B | 1 | 2,385 | 8.1% | 14.4% | 0.56 | .005 |
| B | 2 | 2,367 | 19.8% | 17.4% | 1.13 | 1.000 |
| B | 3 | 2,351 | 18.5% | 17.4% | 1.06 | .940 |
| B | 4 | 2,290 | 19.5% | 17.6% | 1.11 | .990 |

T137 prints no pair counts, so the pair counts are not judged.

## Blind pass

Committed and pushed before either reviewed script was read past its docstring. Against
the report it fails 9 of 42 deciding rows: 6 observed shares off by 0.1 to 0.3 point, the
A position 4 shuffled share, and the A position 1 ratio twice (0.384 against 0.40). The
causes are the braces and the word filter (unstated.csv). The call was the same.

## Committed loader

The committed reader keeps the letters inside braces. Under it 11 of 42 deciding rows
fail: all 8 observed shares (up to 0.5 point), the A position 4 shuffled share and the B
position 1 ratio twice (0.577 against 0.56). No ratio moves by more than 0.02 and the call
holds. See checks_committed_loader.csv.

## Unstated steps

Listed with their effects in unstated.csv. The ones that matter most:

- The report needs the logged-era reader, which deleted braces and their letters.
- Words that are not plain a-z are dropped before positions are counted.
- ch, sh and the four bench gallows count as one first glyph.
- Paragraph-first lines are included, unlike in T130.
- Pairs and shuffles cross paragraph breaks. Kept inside paragraphs (exploratory), the B
  position 1 ratio is 0.75 instead of 0.56, close to the 0.8 bar.

No one-step change in unstated.csv alters the call.

## Wording points

- findings.csv:136 (F135) says positions 2-4 share first glyphs "at shuffle rates". In B,
  positions 2 and 4 are above them: T137's own p is 1.000 at both (results/t135_137.md
  lines 24 and 26), so no shuffle of 200 had a larger share than the real one.
- tasks.csv:138 calls it start-only if positions 2-4 are 0.9 to 1.1x. B position 2 is
  1.13 (results/t135_137.md line 24), outside the band, on the high side. The "vertical
  habit" clause fails either way. These two rows in checks.csv are not deciding and are
  marked fail.
- results/t135_137.md gives a table only: no pair counts and no statement of which lines,
  reader or glyph unit were used.

## Limits

The judged draws use this recount's own seeds. With the reviewed code's seeds, all 32
printed table values come out exactly (exploratory, written after reading the code).
One transliteration (ZL3b) was tested, as in T137.

## What ran

Python 3.14 standard library, macOS, one process at nice 10. IVTFF is
~/Source/voynich-log/dl/ivtff/ZL3b-n.txt. All commands exited 0.

    nice -n 10 python3 -I -B scripts/t1529_recount.py IVTFF results/t1529/blind.json > results/t1529/blind.log
    python3.14 -I -B scripts/t1529_check.py results/t1529/blind.json <scratch>/checks_blind.csv primary > results/t1529/check_blind.log
    nice -n 10 python3.14 -I -B scripts/t1529_reviewed.py IVTFF results/t1529/reviewed.json > results/t1529/reviewed.log
    python3.14 -I -B scripts/t1529_check.py results/t1529/reviewed.json results/t1529/checks.csv > results/t1529/check.log
    python3.14 -I -B scripts/t1529_check.py results/t1529/reviewed.json results/t1529/checks_committed_loader.csv committed_loader > results/t1529/check_committed_loader.log

A second run of each gave byte-identical files (cmp). t1529_reviewed.py also gave
identical output with PYTHONHASHSEED 0 to 4.
