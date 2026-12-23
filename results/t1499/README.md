# T1499: recount of T111 (coupling kept across punctuation)

**Verdict: refuted, on the Dante row only.** T111 says Dante's sentence marks were taken inside verse
lines. The code joins all verse lines into one stream. Inside verse lines the values are 90% and 53%,
not 9% and 20%.

**T111's call still holds.** It rests on the three prose texts, and all their counts and values
reproduce. Every other printed number reproduces too, under the code's conventions.

## The failing case

`results/t109_112.md:31`, "Dante, inside verse lines", against `scripts/t109_112.py:96-97`.

| Dante | T111 | Inside verse lines | Tolerance |
|---|---:|---:|---:|
| Sentence pairs | 6,170 | 1,020 | exact |
| Kept across sentence marks | 9% | 90.4% | 65.5 points |
| Comma pairs | 8,442 | 4,138 | exact |
| Kept across commas | 20% | 52.8% | 14.4 points |

The 9% comes mostly from the verse-line reset that F102 already reports. 5,153 of the 6,170 sentence
pairs straddle a line end.

| Dante pairs, by position | Pairs | Kept |
|---|---:|---:|
| Line end, sentence mark | 5,153 | 0.9% |
| Line end, comma | 4,317 | 7.2% |
| Line end, no mark | 4,839 | 24.2% |
| Inside a line, sentence mark | 1,020 | 90.4% |
| Inside a line, comma | 4,138 | 52.8% |

Every row of this table is against no-mark pairs inside lines. The inside-line counts use no
300-word pages, so they add to slightly more than the joined totals.

The issue says to take the code's convention where the report leaves a step unstated. This step is
stated, and the code does otherwise, so it is judged as stated. Read as "the code's convention", all
deciding rows pass.

## Values under the code's conventions

The recount is the mean over 200 samples with 20 shuffles. The replay uses the code's one sample
(seed 1) and 5 shuffles, rebuilt in `scripts/t1499_judge.py`. Word and pair counts match exactly.

| Kept across | T111 | Recount | Tolerance | Replay |
|---|---:|---:|---:|---:|
| Apicius, sentence | 177 | 139.6 | 118.2 | 177.3 |
| Apicius, comma | 199 | 183.9 | 104.4 | 199.4 |
| Herodotus, sentence | 19 | 32.0 | 35.9 | 18.9 |
| Herodotus, comma | 19 | 21.3 | 27.1 | 18.8 |
| Dioscorides, sentence | 15 | 21.5 | 14.6 | 14.7 |
| Dioscorides, comma | 17 | 16.4 | 8.9 | 17.2 |
| Dante joined, sentence | 9 | 9.5 | 3.7 | 9.2 |
| Dante joined, comma | 20 | 21.6 | 4.6 | 20.4 |
| Voynich A lines | -9 | -7.1 | 12.6 | -8.6 |
| Voynich B lines | 6 | 7.9 | 4.5 | 6.4 |

All values are percentages. Tolerances are in points. The chant barline row (61 to 71%) is taken as
printed.

The Voynich rows use the brace reader of the day T106 was logged, which deletes `{...}`. The committed
reader keeps the letters. It gives -6% and 7%, and 2,384 line pairs in B instead of 2,385. Both are
in `checks.csv` and neither changes the verdict.

## Caveats that do not decide

- **Accents.** The code keeps them. With accents removed, Dioscorides keeps 61% across sentence marks
  (replay 51%). Then only Herodotus is at or under 50%, and the rule gives no sense-break reset.
- **One sample.** The printed values come from one sample. The 200-sample means are higher for
  Herodotus (32% against 19%) and Dioscorides (21% against 15%), so "15-19%" is tighter than the
  data supports. Both stay under 50%.

## Unstated steps

The effect of each, one at a time, is in `unstated.csv`.

- The first 60,000 tokens (words plus marks) of each file.
- NFC and lowercase. Accents and final sigma kept.
- Every tag becomes a space. `<note>` is dropped by a non-greedy match. `<head>` and `<sic>` stay.
- Apicius page heads and closing link tables kept. cp1252 pages read as UTF-8 with replacement.
- Pages of 300 words, with no pair across a page edge.
- Kept is plug-in mutual information of last and first letter, less the mean of 5 shuffles, over one
  no-mark sample of the same size.
- Dante: apostrophes become spaces. The first verse line is skipped. Indented headings and the
  special-character table stay.
- Voynich: line pairs within a page, across paragraphs. Unreadable words are skipped, so their
  neighbors pair. Benched gallows, `ch` and `sh` are one glyph.

## Text slips in T111's files

1. "Inside verse lines" is not what ran: `results/t109_112.md:31`, `tasks.csv:112` and
   `findings.csv:109`, against `scripts/t109_112.py:96-97`.
2. The first verse line is dropped, because the slice starts at "Nel" and loses its indent:
   `scripts/t109_112.py:96-97`, also `scripts/t106_verse.py:23-24`.
3. Headings and the end table count as verse lines (378 words): `scripts/t109_112.py:97`.
4. cp1252 Apicius pages are read as UTF-8: `scripts/t109_112.py:43`.
5. The 60,000-token cap is not in the report: `scripts/t109_112.py:41`. The Herodotus and Dioscorides
   word counts are not the whole texts.

## Independence

`plan.md` and the first pass (`first_pass.json`) were pushed before any T111 code was opened. The
first pass used whole files, folded accents and kept Dante pairs inside lines, so its counts did not
match. The judged pass was written after reading `t109_112.py`, `mx.py`, `t106_verse.py` and parts of
`vx.py`. It imports none of them.

The runner had read `vx.py` and the T125/T126 code in earlier tasks. T111 imports `vx.py`. It was not
opened for this recount before the counts were pushed, and no T111 code was remembered.

## Commands

Run from the repository root. Python 3.14 standard library, one process, on the Mac mini.

| Command | Exit |
|---|---:|
| `nice -n 10 python3.14 -I -B scripts/t1499_recount.py ~/Source/voynich-log/dl results/t1499/first_pass.json` | 0 |
| `nice -n 10 python3.14 -I -B scripts/t1499_judge.py ~/Source/voynich-log/dl results/t1499` | 0 |

Each was run a second time into `<scratch>`, and `cmp` found the outputs identical.
