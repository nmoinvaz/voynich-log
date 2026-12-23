# T1523: recount of T397 (page specificity by slot, F420)

**Verdict: supported.** All 79 deciding rows in `checks.csv` pass. Each cell's label, both controls per cell
and T397's call "undecided" follow.

The numbers are judged under the reviewed code's convention, on my own draws. `replay.tsv` also runs my
code through T397's single random stream (seed 397) and prints every cell of t397.md to the same digits.

| Page specificity | crust prefix | mantle prefix | core | mantle suffix | crust suffix | first 2 | last 2 |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZL A, T397 | .034 | .010 | .035 | .067 | .040 | .044 | .062 |
| ZL A, recount | .0337 | .0115 | .0358 | .0670 | .0402 | .0440 | .0619 |
| ZL B, T397 | .035 | .037 | .021 | .042 | .039 | .040 | .036 |
| ZL B, recount | .0353 | .0367 | .0204 | .0416 | .0385 | .0402 | .0360 |
| Timm, T397 | .071 | .094 | .066 | .104 | .083 | .109 | .099 |
| Timm, recount | .0720 | .0932 | .0661 | .1042 | .0832 | .1090 | .0986 |

The committed code reproduces the logged values, so no older loader is needed.

## Blind pass

`blind_*.tsv` were committed before any T397 or T395 code was read.

- All 20 Voynich slot values, the Voynich first and last values, labels and controls were already within
  tolerance. ZL B had 22,028 conforming tokens against 22,020: no switch in the plan gave all four cells
  exactly, so the closest one was taken (P loci, no fRos).
- Timm was off (I counted the file's `#` property lines as text).
- Five of the six language values were off (I used the whole Bible with accents).

## Steps the reports leave open

One step undone at a time, from `unstated.csv`. "Outside" counts judged values that would fail.

| Step the code takes | Code line | Other choice | Outside | Largest change |
|---|---|---|---:|---:|
| Paragraph loci only | t328_gap_junction.py:18 | all loci | 11 of 40 | .0039 |
| fRos left out | t328_gap_junction.py:16 | kept | 1 of 40 | .0005 |
| `<~>` removed, sides join | t328_gap_junction.py:22 | split | 1 of 40 | .0003 |
| First and last units over all words | t397_slot_topic.py:70 | conforming words only | 1 of 40 | .0022 |
| Timm `#` lines skipped | t397_slot_topic.py:84 | counted as text | 9 of 10 | .0224 |
| Units kept as a pair | t397_slot_topic.py:44 | joined string | 0 of 40 | .0000 |
| Bible: first 60,000 words, accents stripped | t397_slot_topic.py:58-60 | whole file, accents kept | 5 of 6 | .0052 |
| Bible: accents stripped | t397_slot_topic.py:58 | kept | 3 of 6 | .0061 |
| Bible: stops at 60,000 words | t397_slot_topic.py:60 | whole file | 6 of 6 | .0052 |
| Plant each core with probability .5 | t397_slot_topic.py:81 | exactly half per page | 0 of 8 | .048 |

Glyph units come from `vx.glyphs` (song_check.py:22) and match the plan. The .048 in the last row is draw
noise inside a wide tolerance.

## Text slips (not deciding)

1. findings.csv:421: "The Timm generator is about twice as page-specific as the Voynich in every slot".
   Against ZL the ratio runs from 1.56 (A mantle suffix) to 8.10 (A mantle prefix).
2. findings.csv:421: "Voynich (~90-220 words)". A pages average 98 words (median 86), B pages 280 (292).
3. findings.csv:421: "Bible chapters (~500)". The chapters used average 506 (Latin), 668 (Italian) and
   671 (German).
4. t397.md:17 and F420 say "Bible chapters as pages" without saying that only the first 60,000 words are
   used (119, 90 and 90 chapters).
5. t397_slot_topic.py:10: "half the non-empty cores on each page". Line 81 replaces each with probability
   .5.
6. t397_slot_topic.py:5-6 reads as if first and last units use conforming tokens. Line 70 uses all words.

## Caveats on the finding

- "The reverse of Latin, Italian and German" depends on accent stripping for Italian. With accents kept,
  Italian's last two letters are more page-specific than its first two, in the whole Bible (.048 against
  .046) and in the first 60,000 words (.054 against .053). Latin and German keep their direction.
- "B's gallows choice is nearly page-neutral": B's core (.020) is half of its other slots, but far above
  the shuffled-core control (.003 or less in T397, .001 or less here).
- The planted-core control is loose: its value varies by about .01 between draws (sd), and it passes in
  40 of 40 draws in every cell.

## Commands

`bash scripts/t1523_all.sh <dir>` writes every output to `<dir>`. Each step ran with exit 0 (`run.log`).
A second run is byte-identical (`cmp`) on the seven TSV files, checks.csv and unstated.csv.
`results/t1523` holds the first run; its `checks.log` is copied from the second.

## Independence and setup

- Read before the counts were committed: t397.md, t395.md, the T397 and T395 rows, F418, F420 and the two
  quoted docstrings. results/t397/run.log was not read until afterwards.
- T397 imports `vx`, `mx`, `t227_228`, `t328_gap_junction` and `t395_slot_columns`. Earlier tasks of mine
  read vx.py, `t328_gap_junction.lines` and `t227_228.bible_u`. None was opened here before the commit, and
  my blind loader differed from `lines` (`<~>`). I do not remember any T397 or T395 code.
- The issue names surface-laptop-4 and Python 3.10. This ran on macOS with Python 3.14, standard library
  only, one process at nice 10.
