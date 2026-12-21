# T389: calibration panel

Issue #32, branch `agent/t389-panel` (base a0a4184), archive revision 816e49d8, ZL3b-n only.

The rule and panel were fixed and posted before the panel run: https://github.com/nmoinvaz/voynich-log/issues/32#issuecomment-7905212418. Only a timing check on the Voynich and the Latin Bible ran first.

Files:

| File | Contents |
|---|---|
| `scripts/t389_panel.py` | Driver. Calls each item's core function unchanged, with its own seeds and its own Voynich-side threshold. |
| `scripts/t389_report.py` | Tables and verdicts. |
| `scripts/t389_explore.py` | One exploratory check. |
| `stage1.md`, `stage2.md`, `verdicts.md` | Tables. |
| `stage*_*.jsonl` | Raw rows. |
| `stage*_*.log` | Run logs with timings. |
| `explore.jsonl` | The exploratory row. |

The Voynich rows reproduce the logged numbers:

| Item | Logged value | This run |
|---|---|---|
| 1 | both-off minus first-off .85 / .54; best cells a2b1 / a1b1 | same |
| 2 | junction z 33.3 / 102.2, same-glyph z −6.8 / −6.8 | same |
| 3 | 6.04 / 3.03 and 11.79 / 5.12 | same |
| 4 | break z −1.3, gap z 1.31 | same |
| 5 | combined z 1.02 | same |
| 6 | peak .053, z 7.1 | same |
| 8 | m +.142, z 36 | same |
| 10 | end lock .777 | same |

## Verdicts

Panel: 14 texts poured into the Voynich's lines (stage 1, all items), plus 5 texts in their own lines (stage 2, items 4, 5, 6, 8, 10). "Positive" means the item's own Voynich-side threshold calls the text like the Voynich.

| Item | Verdict | Voynich rank, stage 1 / 2 | Panel positive | No plaintext | Plaintext, no cipher | Cipher | Shuffled Voynich |
|---|---|---|---:|---:|---:|---:|---|
| 1 Three parts | **Voynich-specific** | 1 of 16 / - | 0/14 | 0/2 | 0/9 | 0/3 | − |
| 2 Junction (with same-glyph avoidance) | **Voynich-specific** | 1 of 16 / - | 1/14 | 0/2 | 1/9 | 0/3 | − |
| 3 First glyph first (panel-defined rule) | **Voynich-specific** | 1 of 16 / - | 0/14 | 0/2 | 0/9 | 0/3 | − |
| 4 Stops at pen jumps | **Voynich-specific** | 1 of 16 / 2 of 7 | 1/19 | 0/4 | 1/12 | 0/3 | − |
| 5 Openings carry no message | **generic** | 10 of 16 / 4 of 6 | 13/18 | 2/4 | 8/11 | 3/3 | + |
| 6 Vertical echo | **Voynich-specific** | 1 of 16 / 3 of 7 | 1/19 | 1/4 | 0/12 | 0/3 | − |
| 7 Word is one unit | **generic** | 1 of 16 (tied with 8) / - | 8/14 | 0/2 | 8/9 | 0/3 | − |
| 8 Line-end form | **Voynich-specific** | 1 of 16 / 2 of 7 | 1/19 | 1/4 | 0/12 | 0/3 | − |
| 10 End lock | **Voynich-specific** | 1 of 16 / 1 of 7 | 0/19 | 0/4 | 0/12 | 0/3 | − (not counted, declared) |

Groups:

| Group | Texts |
|---|---|
| No plaintext | chant, Timm re-cut, Timm own lines, Gaskell gibberish |
| Plaintext, no cipher | Latin, Italian, German, Hebrew and Greek Bibles; Pliny; Dioscorides; Apicius; Sworn Book; Dante; Regimen; hymns |
| Cipher | Naibbe; Mantua 1401; Tranchedino, all on Pliny |

Hymns cannot take item 5: only 72 lines have 6+ words.

## One sentence per item, for the log

1. **Three parts.** No text poured into the Voynich's lines shows both word ends adapting to the neighbors (0 of 14: natural texts, ciphers, Timm, chant), so item 1 is Voynich-specific on this panel.
2. **Junction.** The junction alone is generic: every natural text, both period ciphers, Timm and chant reach MI z ≥ 4 (Naibbe does not). Only avoiding the same glyph across the space is rare: it is passed by the Voynich and one natural text, the Sworn Book (same-glyph z −4.7 / −6.2), and Italian B reaches −6.7 but A only −2.9.
3. **First glyph first** (rule set for the panel before the run, since the item had none). In every panel text but Naibbe, the ending predicts the rest of the next word more than its first glyph (natural texts 21–69 against 1–18), the reverse of the Voynich. Naibbe's links are too weak for either (z ≤ 3.9). The order is Voynich-specific.
4. **Stops at pen jumps.** The line-break reset is not unique to the Voynich in verse. Latin hymns in their own lines stop the junction at the verse break (break z −0.2 against in-line 5.0, low power). Dante keeps a tenth of it at the Voynich's pair count (3.7 against 36.7, exploratory), where the Voynich keeps none (−1.3 against 40.9). The stem-gap half could not be calibrated, since no panel text has gaps.
5. **Openings carry no message.** The item is generic, as an absence must be: 13 of 18 panel texts and the shuffled Voynich show no opening key. Exploratory: running text produces false keys (Latin Bible 3.2, Sworn Book 4.9, Timm in its own lines 6.5, Dante 12.4, chant 52), so the test also picks up local context.
6. **Vertical echo.** No natural text in its own lines echoes (Dante +.016, z 1.3), but Timm's self-citation generator in its own 29-line pages does, more than the Voynich (+.082, z 5.3 against +.053). The echo separates the Voynich from language, not from a copying generator.
7. **Word is one unit.** This item is generic by design. 8 of 9 natural texts split like words (Pliny does not), while all three ciphers, Timm and chant do not (0 of 5). It groups the Voynich with natural words.
8. **Line-end form.** No natural text in its own lines has a line-end form (Dante's best: `a` +.019 at z 5.6, under the .02 bar). Timm's generator in its own lines does (`m` +.25, z 31; its settings turn on word-final substitutions), so line-final `m` is matched by a generator that was built to copy it.
10. **End lock.** No panel text reaches the Voynich's .777. The closest are Naibbe (.743) and Timm (.712), both built from Voynich word tables. This repeats T402 on this panel.

## What the verdicts do and do not show

- **Stage 1 rows for items 4, 6 and 8 cannot come out positive.** A poured text runs on across line breaks and has no vertical contact or line-end writing, so these rows only show that the tests do not fire falsely. For those items the real calibration is stage 2: five texts, two of them small (Regimen 2,525 words, hymns 1,571).
- **Under the 20% bar, one positive in 14–19 still counts as "specific".** That positive matters most for items 6 and 8: the Voynich's vertical echo and line-final `m` set it apart from language and ciphers, but not from Timm's generator in its own lines. The same holds for item 2's same-glyph avoidance, which one natural text has.
- **Ranks use one fixed score per item.** Item 4's score (in-line median minus break z) grows with sample size. That is why Dante ranks above the Voynich in stage 2. At an equal pair count the Voynich's drop is larger: 42.2 against 33.0 (exploratory).
- **Item 3 has a panel-defined rule.** Item 10's shuffled row is not counted. Both choices were declared before the run.

## Not run

- Menota diplomatic text: not on disk.
- Timm generator with fresh seeds: running the downloaded Java needs approval.
- Planted positive controls on each panel text. Each item's original positive control ran on the Voynich layout only.
- IT2a, Herodotus, the astrolabe tables and the basse danse: outside the brief's panel.
- Item 1's Stolfi-layer tie (T395) and item 5's capacity premise: no core function with a threshold.

## Inputs and their limits

- **Sworn Book.** `dl/magic/juratus.htm` is Royal 17 A xlii: Middle English with Latin prayers, not the Latin *Liber iuratus*.
- **Apicius and Timm re-cut.** Short streams (Apicius 7.7k words, Timm 10.8k), so they fill only the leading whole pages of each layout. Longer texts start B after A's words.
- **Gibberish.** The 38 samples are pooled, with their own pages and paragraphs. Item 10's windows cross sample boundaries; T402 instead used the first 150 words of each sample.
- **Chant.** `mx.sample` (40,000 sung words, seed 1), with each sung word written as its pitch string.
- **Item 5 in stage 2.** Own-line texts have one layout, so their "combined z" is that layout's z (seed 11). The Voynich's z is (zA + zB) / √2, as in T326.
- **Regimen.** The pages listed in `dl/regimen/pages.txt` give only 397 lines through `t387.regimen_lines`.

## Timings

All runs were local, at most 2 processes under `nice -n 10`.

| Stage | Texts | Items | Wall time | Slowest item per text |
|---|---:|---|---|---|
| 1 | 16 | 1, 2, 3, 4, 5, 6, 7, 8, 10 | 32 min | 4 (40–225 s) |
| 2 | 5 | 4, 5, 6, 8, 10 | 8 min | 8 on Dante (137 s) |
