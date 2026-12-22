# T481 · Sworn Book control for T389

Fixed before rerunning #97. The comparison is between the stored stage 1 Sworn Book cells in
`results/t389/stage1_b.jsonl` and the same tests on one witness.

## Text

Use the local `dl/magic/juratus.htm` (SHA-256
`43f9c0dc9123091c5037bcedcb7cbd17269fecd1a12ff949c47409c8df85ad62`).
The editor identifies the left column as Royal 17 A xlii at lines 382–392. Take that column from
1r through the last prayer on 70v (table starts at line 453, last original cell ends at line 11867
or thereabouts, before the spanning editorial note at line 11886). This is historical English in
original spelling with Latin passages and ritual names. The audit calls it Middle English.
Do not treat the sample as monolingual or assign it a precise date.

Keep first cells of outer rows, including names in nested tables. Exclude spanning cells, notes,
modernized parallels, comments, bracketed additions, folio labels, the Sloane continuation and the
separate work beginning at 71r. Keep inline letters together, including superscripts and drop caps.
Use spaces at block and cell boundaries. Rejoin words split by a hyphen at a marked or physical
line break. Decode entities, fold case, read thorn plus superscript e as the, and take runs of
a–z or thorn as in voces. Keep other abbreviations. Do not supply missing readings.

## Controls and decision

Before scoring, require all of the following.

- Match the source digest, 140 folio markers and the opening and closing words of the Royal column.
- Check an artificial row with a split word, inline letters, a note, a parallel and a nested table.
- Cross-check the word count and ten most frequent words with counts against a separate extraction
  directly from the source rows. Check the opening cell against a manual reading as well.
  Stop on any discrepancy and record the cause before proceeding.

Import t389_panel unchanged. Pass the cleaned stream to poured, item2 and item7 with the original
seeds, thresholds and layout offsets. Item 2 requires MI z ≥ 4 and identical-letter z ≤ −4 in
both layouts. Item 7 requires all three ratios in the word-like band in both layouts.
Report both layouts and both joint calls, even if neither changes. The two layouts can reuse
words on short inputs. A difference cannot isolate the effects of length, content and tokenization.
