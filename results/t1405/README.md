# T1405: independent recount of T156 (detachable line-first glyph), issue #1008

## Verdict: supported (under the reviewed code's conventions; the blind reading did not match)

Under the conventions listed below, every deciding value of the T156 Voynich table matches to its last printed digit: counts, shares, ordinary shares and Fisher p for A, A opening o/d/y/q, B and B opening d/q/y/s (68 of 68 checks, 0 failing; `checks.csv`). The full floats logged under the table also match (share to 1e-12, p to 1e-9 relative). The calls follow: both pooled rows pass the rule, and the per-glyph rows carry the mix reading.
A blind pass built only from the T156 text, row and F158 did not match: none of its 10 rows has the logged counts. Six steps the text leaves unstated decide the numbers. They are the plan defects listed below, not failing checks.

No loader split: the committed loader (letters inside `{...}` kept) reproduces the logged table by itself. Deleting them (the pre-T796 reading) fails 59 of 68 checks, so the logged values were not made with that reading. The committed T156 function, run once after the recount (`reviewed_t156_run.txt`), prints the same table.

## Results (adopted conventions; exact Fisher, no draws)

| Row | Line-first n | Rest is a word | Mid-line n | Rest is a word | Gap (points) | Ordinary | p |
|---|---:|---:|---:|---:|---:|---:|---:|
| A | 1,295 | 84.8% | 9,024 | 77.1% | +7.70 | 80.6% | 5.4e-11 |
| A, o | 259 | 79.5% | 1,540 | 74.5% | +5.06 | 80.6% | 0.046 |
| A, d | 235 | 92.8% | 1,402 | 90.5% | +2.25 | 80.6% | 0.16 |
| A, y | 216 | 83.8% | 397 | 76.6% | +7.22 | 80.6% | 0.022 |
| A, q | 196 | 84.2% | 896 | 77.6% | +6.62 | 80.6% | 0.023 |
| B | 1,912 | 86.1% | 19,869 | 75.0% | +11.16 | 86.7% | 7.5e-31 |
| B, d | 369 | 92.7% | 1,143 | 92.7% | -0.06 | 86.7% | 0.57 |
| B, q | 300 | 92.7% | 3,832 | 92.2% | +0.42 | 86.7% | 0.45 |
| B, y | 299 | 84.6% | 503 | 85.5% | -0.87 | 86.7% | 0.67 |
| B, s | 293 | 94.2% | 241 | 94.2% | +0.01 | 86.7% | 0.57 |

Paragraphs: A 234, B 478 (one-line paragraphs kept; they add no line 2+ words).
Latin flourish control: taken as printed, not recomputed.

## Calls

| Call | Follows? | Basis |
|---|---|---|
| Pooled rule passes in A | yes | line-first 84.8% > 77.1%, p 5.4e-11 < .01, 4.2 points above ordinary 80.6% |
| Pooled rule passes in B | yes | 86.1% > 75.0%, p 7.5e-31, 0.6 points under ordinary 86.7% |
| B per glyph: no gap | yes | gaps -0.87 to +0.42 points, all p >= .45 |
| A per glyph: small gaps | yes, weakly | +2.25 to +7.22 points against +7.70 pooled; o, y, q have p .046, .022, .023 uncorrected; over four tests (Bonferroni) they are .18, .087, .092. y and q are close to the pooled gap |
| "Mix effect, undecided" | follows | In B the pooled gap (+11.16) vanishes inside each of the four commonest openings; the rule's mid-line group is not weighted by opening glyph |

The Bonferroni line is exploratory (chosen after seeing the table).

## Unstated steps

Each row flips one step from the adopted reading (`unstated.csv`, 68 checks per run). Source: the reviewed code, read after the blind pass.

| # | Step | Adopted (reviewed code) | If flipped | Effect | Source |
|---|---|---|---|---|---|
| 1 | Where "mid-line" words come from | Every non-first word of every line in the paragraphs, line 1 included; the task text says lines 2 on | Lines 2 on only | mid n A 7,481, B 15,736; 32 fail | t156_161.py:52,55 |
| 2 | Vocabulary the remainder must be in | Set of those same mid-line words (line 1 included) | Lines 2 on only | shares fall about 1 point; 35 fail | t156_161.py:52 |
| 3 | One-glyph words | Dropped from line-first and mid-line groups (empty remainder); still in the vocabulary | Kept, empty remainder counts as no word | A 1,323 / 9,489, B 1,988 / 20,387; 44 fail | t156_161.py:54-55 |
| 4 | "Same first glyph" group | Mid-line words opening with any glyph that opens a line-first word, pooled unweighted | All mid-line words | mid n A 9,157, B 20,004; 10 fail | t156_161.py:55 |
| 5 | "Ordinary words" column | Share of all mid-line words that occur more than once | Share whose drop is a word | A 73.0%, B 73.0% (not 80.6, 86.7); 12 fail | t156_161.py:53 |
| 6 | Per-glyph rows | Four commonest line-first openings, drop test on the pooled mid-line group of that glyph | | n per glyph as logged | t156_161.py:57-58 |
| 7 | Glyph | EVA token: cth ckh cph cfh ch sh one glyph | One per letter | not run; the blind pass used the token reading and fails for other reasons | vx.py:74, song_check.py:22 |
| 8 | Gap `<->` | Splits words | Joins them | A mid n 8,565; 57 fail | t130_133.py:17 |
| 9 | Gap `<~>` | Tag removed, so it joins neighbors | Splits | B mid n 19,875; 11 fail | t130_133.py:18 |
| 10 | `{...}` | Letters kept | Deleted (logged era) | 59 fail | t130_133.py:19 |
| 11 | `[a:b]` | First alternative | Second | 56 fail | t130_133.py:17 |
| 12 | Apostrophe | Word containing `'` dropped (a-z only) | Apostrophe removed, word kept | 54 fail | t130_133.py:19 |
| 13 | Paragraph start | `<%>`, a page change, or a locus marked `@` | `<%>` and `*` only | B line-first 1,910; 9 fail | t130_133.py:17 |
| 14 | Language | `$L=A` or `$L=B` on the page header; pages without it are excluded | | | t130_133.py:13 |
| 15 | Paragraph types | Loci typed `P` or `P?` only; `,` splits words like `.` | | | t130_133.py:15,19 |
| 16 | Fisher | One-sided exact, 2x2 [line-first yes/no; mid yes/no]; printed with 2 significant digits | | | t127_129_092.py:47 |

Steps 1, 2 and 5 are plan defects that matter: the report calls the group "mid-line words, same first glyph" and the task says "lines 2 on", but both the group and the vocabulary include paragraph first lines, and "ordinary words" is a repetition share, not a drop share. A reader following the text gets A 1,299 / 7,804 and B 1,978 / 16,065 (`blind/`), with pooled p 1.1e-11 and 1.3e-19; the calls (A and B pass) would be the same, the numbers would not.

## How independent

- Before the blind pass: the issue text, the T156 section, task row and F158, and the research archive's method notes. I also read the T1376 README (a recount of T158 on the same ZL3b reader), which gave me the tag and word-filter conventions; that is not independent of earlier recounts.
- Not read before the blind pass: `t156_161.py` and its imports. The blind outputs and sha256 sums are in `blind/` (`SHA256`, with a UTC stamp). Nothing was committed (no credentials on this sprite).
- Read after: `t156_161.py`, `t130_133.py`, `vx.py`, `t127_129_092.py`. `t1405_adopted.py` imports none of them; the committed T156 was run only once, afterwards, for `reviewed_t156_run.txt`.

## Acceptance

| Criterion | Result |
|---|---|
| plan.md before any check | yes (`plan.md`; blind outputs stamped after it) |
| checks.csv, failing cases as file:line | 68 rows, 0 failing; each row carries the logged line (`results/t156_161.md:6-15`, floats at line 17) |
| README with verdict and unstated-steps table | this file |
| Two runs byte-identical | yes, `diff -r run1 run2` empty |
| Tolerances | all values are counts or exact closed-form tests: equal at the printed digits, no draws; negative control: each single flip above fails 9 to 59 checks, so the checks can fail |

Plan note: my plan's step 9 and step 7 guessed wrongly (ordinary = drop share; comparison group adjusted after the counts); both are in the unstated table.

## Files

| File | What |
|---|---|
| `plan.md` | plan and tolerances, written before counting |
| `blind/` | first pass from the stated rule (script copy, `recount.json`, `stdout.txt`, `SHA256`) |
| `checks.csv`, `unstated.csv`, `adopted_rows.csv` | adopted checks, flips, rows |
| `run1/`, `run2/` | the two byte-identical runs |
| `reviewed_t156_run.txt` | committed `t156_161.py` output, run after the recount |
| `scripts/t1405_recount.py`, `scripts/t1405_adopted.py` | blind and adopted scripts |
